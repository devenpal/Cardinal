"""Adapters for saved HTML, historical CSV exports and the city's open data feed."""
import csv
import hashlib
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from lxml import html

PRESS = "https://homicide.latimes.com/"
CITY = "https://data.lacity.org/resource/2nrs-mtv8.json"


def download(url):
    with urlopen(url, timeout=20) as response:
        data = response.read(10_000_001)
    if len(data) > 10_000_000:
        raise ValueError("Response exceeds 10 MB. Use a smaller local snapshot.")
    return data


def day(value):
    value = re.sub(r'(?i)^(?:died|death date|on)[: ]+', '', value.strip()).replace('.', '')
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%b %d, %Y", "%B %d, %Y"):
        try:
            return datetime.strptime(value.split("T")[0].split(" 00:")[0], fmt).date()
        except ValueError:
            pass
    raise ValueError("Unsupported date")


def archive(cards):
    rows, rejected = {}, 0
    for card in cards:
        try:
            label = card.xpath(".//div[normalize-space(text())='Died on']")[0]
            dates = label.xpath("following-sibling::div")
            street = dates[1].text_content().strip()
            if not street:
                raise ValueError
            published = day(card.xpath(".//time/@datetime")[0])
            md = dates[0].text_content().strip()
            when = day(f"{md}, {published.year}")
            if when > published:
                when = when.replace(year=published.year - 1)
            heading = card.xpath(".//h2")[0].text_content()
            age = re.search(r',\s*(\d{1,3})\b', heading)
            key = hashlib.sha256(card.xpath(".//a/@href")[0].encode()).hexdigest()[:12]
            rows[key] = dict(id=key, date=when, street=street, inferred=True,
                             age=int(age[1]) if age else 0)
        except (IndexError, ValueError):
            rejected += 1
    if not rows:
        raise ValueError("No usable archive cards. Inspect the HTML.")
    return list(rows.values()), rejected


def reports(raw):
    root = html.fromstring(raw.decode("utf-8") if isinstance(raw, bytes) else raw)
    cards = root.xpath("//article[.//a[contains(@href, '/post/')]]")
    if cards:
        return archive(cards)
    badges = root.find_class("post-list-badge")
    if not badges:
        raise ValueError("No report cards. Check markup or supply rendered HTML.")
    rows, rejected = {}, 0
    for badge in badges:
        # Keep each location inside its own card, even if a sibling is incomplete.
        card = next((n for n in badge.iterancestors()
                     if len(n.find_class("post-list-badge")) == 1
                     and n.find_class("death-date") and n.xpath(".//h2")), None)
        if card is None:
            rejected += 1
            continue
        headings, dates = card.xpath(".//h2"), card.find_class("death-date")
        streets = [n.text_content().strip() for loc in badge.find_class("badge-location")
                   for n in loc.xpath(".//li[not(.//a)]") if n.text_content().strip()]
        if len(headings) != 1 or len(dates) != 1 or len(streets) != 1:
            rejected += 1
            continue
        try:
            when = day(dates[0].text_content())
        except ValueError:
            rejected += 1
            continue
        age = re.search(r',\s*(\d{1,3})\b', headings[0].text_content())
        identity = f"{when}|{streets[0]}|{headings[0].text_content().strip()}"
        key = hashlib.sha256(identity.encode()).hexdigest()[:12]
        rows[key] = dict(id=key, date=when, street=streets[0], age=int(age[1]) if age else 0)
    if not rows:
        raise ValueError("Every card failed validation. Inspect date and location selectors.")
    return list(rows.values()), rejected


def police(records):
    rows, rejected = {}, 0
    for record in records:
        r = {k.lower().replace(' ', '_'): str(v or '').strip() for k, v in record.items() if k}
        try:
            if r["crm_cd"] != "110":
                continue
            if not r["dr_no"] or not r["location"]:
                raise ValueError
            rows[r["dr_no"]] = dict(id=r["dr_no"], date=day(r["date_occ"]),
                                    street=r["location"], age=int(r.get("vict_age") or 0))
        except (ValueError, KeyError, AttributeError):
            rejected += 1
    if not rows:
        raise ValueError("No valid code 110 records. Check schema and date coverage.")
    return list(rows.values()), rejected


def load(page, city):
    raw = Path(page).read_bytes() if page else download(PRESS)
    articles, bad = reports(raw)
    if city:
        with open(city, encoding="utf-8-sig", newline="") as f:
            events, skipped = police(csv.DictReader(f))
    else:
        dates = [r["date"] for r in articles]
        start, end = min(dates) - timedelta(days=7), max(dates) + timedelta(days=2)
        params = {"$select": "dr_no,date_occ,location,vict_age,crm_cd",
                  "$where": f"crm_cd='110' AND date_occ >= '{start}T00:00:00' AND date_occ < '{end}T00:00:00'",
                  "$order": "dr_no", "$limit": 5000}
        records = json.loads(download(CITY + "?" + urlencode(params)))
        if len(records) >= 5000:
            raise ValueError("City query hit its cap. Use a local CSV.")
        events, skipped = police(records)
    return articles, events, bad + skipped


def demo():
    examples = [(1, "Pine", 34), (3, "Laurel", 42), (5, "Grove", 27),
                (8, "Brook", 51), (10, "Alder", 38), (15, "Mesa", 23)]
    cards, records = [], []
    for i, (d, road, age) in enumerate(examples):
        cards.append(f"""<article><h2>Sample {i}, {age}</h2>
          <div class="death-date">2024-05-{d:02}</div>
          <div class="post-list-badge"><ul class="badge-location">
          <li>1200 block of {road} Avenue</li><li><a>Example</a></li></ul></div></article>""")
        if i == 5:
            continue
        for j in range(2 if i == 1 else 1):
            records.append(dict(dr_no=f"D-{100+i*2+j}", crm_cd="110",
                                date_occ=str(date(2024, 5, d - (i == 2))),
                                location=f"1200 {road if i != 3 else 'Cedar'} AV",
                                vict_age=age if i != 4 else 0))
    return reports("".join(cards))[0], police(records)[0], 0
