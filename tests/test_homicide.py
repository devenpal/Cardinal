from unittest import TestCase
from pathlib import Path
import json
from homicide import compare, CARDS, day, build

class Audit(TestCase):
    def test_missing_block(self):
        self.assertEqual(compare(CARDS[0],dict(date=day('2023-12-12'),street='2400 S FLOWER ST',age=27)),[True,True,None,True])

    def test_conflict(self):
        self.assertEqual(compare(CARDS[1],dict(date=day('2023-12-09'),street='1600 W 71ST ST',age=31)),[False,True,False,False])

    def test_no_partial_input(self):
        for rows in ([],[{}]*5000):
            with self.assertRaises(ValueError):build(rows)

    def test_snapshot_links(self):
        rows=json.loads(Path('data/homicide.json').read_text())
        self.assertEqual(len(set(r['dr'] for r in rows)),16)
        self.assertEqual(len(set(r['url'] for r in rows if 'url' in r)),9)
        for r in rows:
            self.assertRegex(r['dr'],r'^\d{9}$')
            if 'url' in r:self.assertRegex(r['url'],r'^https://homicide\.latimes\.com/post/[a-z0-9-]+/$')
