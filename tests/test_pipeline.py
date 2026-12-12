import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import crime
import linkage
import sources


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = linkage.train()

    def setUp(self):
        self.a, self.b, _ = sources.demo()
        self.idx = linkage.index(self.b)

    def test_tie(self):
        status, rows = linkage.rank(self.model, self.a[1], self.idx)
        self.assertEqual(status, "Review")
        self.assertEqual(rows[0]["score"], rows[1]["score"])

    def test_empty(self):
        self.assertEqual(linkage.rank(self.model, self.a[0], {}), ("Unmatched", []))

    def test_block_and_alias(self):
        self.assertEqual(linkage.address("1200 block of Pine Avenue"), linkage.address("1240 PINE AV"))

    def test_missing_age(self):
        self.assertEqual(linkage.features(self.a[4], self.b[-1])[2:4], [0, 0])

    def test_age_conflict(self):
        event = dict(self.b[0], age=69)
        status, _ = linkage.rank(self.model, self.a[0], linkage.index([event]))
        self.assertNotEqual(status, "Suggested")

    def test_markup_drift(self):
        with self.assertRaises(ValueError):
            sources.reports("<h1>New format</h1>")

    def test_handles_partial_card_and_duplicates(self):
        card = """<article><h2>Test, 21</h2><div class="death-date">May 5, 2024</div>
        <div class="post-list-badge"><ul class="badge-location"><li>1200 Main</li></ul></div></article>"""
        with patch("sources.download", side_effect=[
            (card.replace("1200 Main", "") + card*2).encode(),
            b'[{"dr_no":"1","date_occ":"2024-05-05T00:00:00","location":"1200 MAIN","crm_cd":"110"}]'
        ]):
            a, b, rejected = sources.load(None, None)
        self.assertEqual((len(a), len(b), rejected), (1, 1, 1))
        self.assertNotIn("Test", str(a))

    def test_city_schema(self):
        r = {"DR_NO": "123", "DATE OCC": "05/05/2024", "LOCATION": "1200 MAIN", "Crm Cd": "110"}
        rows, rejected = sources.police([r, r, {}, dict(r, DR_NO="999", **{"Crm Cd": "210"})])
        self.assertEqual((len(rows), rejected), (1, 1))

    def test_replay_and_escape(self):
        self.a[0]["street"] = "</script><script>alert(1)</script>"
        with tempfile.TemporaryDirectory() as d:
            for _ in range(2):
                page = crime.publish((self.a, self.b, 0), self.model, Path(d))
            self.assertNotIn("</script><script>", page.read_text())
            with sqlite3.connect(Path(d) / "runs.sqlite") as db:
                self.assertEqual(db.execute("select count(*) from runs").fetchone(), (1,))

    def test_benchmark(self):
        m = linkage.evaluate(self.model)
        self.assertGreater(m["top1"], m["nearest_day"])
        self.assertGreater(m["precision"], .90)
        self.assertGreater(m["recall"], .55)

    def test_archive_year_rollover(self):
        card = """<article><a href="/post/example/"><div>Died on</div>
        <div>Dec 29</div><div>1200 Main</div><h2>Sample, 33</h2>
        <time datetime="2024-01-03T12:34:00Z"></time></a></article>"""
        rows, bad = sources.reports(card)
        self.assertEqual(str(rows[0]["date"]), "2023-12-29")
        self.assertTrue(rows[0]["inferred"])
        self.assertEqual(bad, 0)
