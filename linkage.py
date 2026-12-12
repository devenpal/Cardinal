"""Pairwise learning and conservative, abstaining retrieval."""
import random
import re
from collections import defaultdict
from datetime import date, timedelta
from difflib import SequenceMatcher

from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ALIASES = dict(avenue="av", ave="av", street="st", boulevard="blvd", road="rd",
               drive="dr", south="s", north="n", east="e", west="w")
FEATURES = ["Street similarity", "Block agrees", "Age agrees", "Age conflicts",
            "Same day", "Days apart"]
MIN_SCORE, MIN_GAP = .85, .20


def address(value):
    tokens = re.findall("[a-z0-9]+", value.lower())
    block = int(tokens.pop(0)) // 100 if tokens and tokens[0].isdigit() else None
    return block, " ".join(ALIASES.get(t, t) for t in tokens if t not in {"block", "of", "the"})


def features(a, b):
    left, x = address(a["street"])
    right, y = address(b["street"])
    delta = abs((a["date"] - b["date"]).days)
    known = a["age"] > 0 and b["age"] > 0
    return [SequenceMatcher(None, x, y).ratio() if x and y else 0,
            int(left is not None and left == right),
            int(known and a["age"] == b["age"]), int(known and a["age"] != b["age"]),
            int(delta == 0), delta]


def cases(seed, size, roads):
    """Generate labeled groups including missing matches and plausible distractors."""
    rng = random.Random(seed)
    for i in range(size):
        road, other = rng.sample(roads, 2)
        number = rng.randrange(1, 45) * 100
        age = rng.randrange(18, 81)
        a = dict(date=date(2024, 1, 10), street=f"{number} block of {road} Street", age=age)
        group = []
        present = rng.random() < .75
        for j in range(6):
            truth = present and j == 0
            street = road if rng.random() < (.97 if truth else .28) else other
            if rng.random() < .12:
                street = street[:-1]
            block = number if rng.random() < (.95 if truth else .3) else number + 100
            offset = rng.choice([0, 0, 0, 1, 2, 4] if truth else range(-1, 8))
            years = age if rng.random() < (.94 if truth else .12) else rng.randint(18, 80)
            b = dict(id=str(j), date=a["date"] - timedelta(days=offset),
                     street=f"{block} {street} ST", age=years if rng.random() > .15 else 0)
            group.append(b)
        rng.shuffle(group)
        yield a, group, "0" if present else None


def train():
    pairs = [(features(a, b), int(b["id"] == target))
             for a, group, target in cases(42, 650, ["Pine", "Main", "Lake", "Hill", "First"])
             for b in group]
    x, y = zip(*pairs)
    return make_pipeline(StandardScaler(), LogisticRegression()).fit(x, y)


def index(events):
    by_day = defaultdict(list)
    for event in events:
        by_day[event["date"]].append(event)
    return by_day


def rank(model, article, by_day):
    candidates = [b for days in range(-1, 8)
                  for b in by_day.get(article["date"] - timedelta(days=days), [])]
    if not candidates:
        return "Unmatched", []
    x = [features(article, b) for b in candidates]
    scores = model.predict_proba(x)[:, 1]
    effects = model[0].transform(x) * model[1].coef_[0]
    ranked = sorted([dict(record=b, score=float(s), values=v, effects=e.tolist())
                     for b, s, v, e in zip(candidates, scores, x, effects)],
                    key=lambda r: (-r["score"], r["record"]["id"]))
    top = ranked[0]
    gap = top["score"] - (ranked[1]["score"] if len(ranked) > 1 else 0)
    if top["score"] < .25:
        status = "Unmatched"
    elif (top["score"] >= MIN_SCORE and gap >= MIN_GAP and top["values"][0] >= .8
          and top["values"][1] and not top["values"][3]):
        status = "Suggested"
    else:
        status = "Review"
    return status, ranked


def evaluate(model):
    correct = total = suggested = hits = present = baseline = 0
    for a, group, target in cases(913, 400, ["Magnolia", "Maple", "Cypress", "Sunset", "Union"]):
        status, ranked = rank(model, a, index(group))
        if target is not None:
            present += 1
            hits += ranked[0]["record"]["id"] == target
            nearest = min(group, key=lambda b: abs((b["date"] - a["date"]).days))
            baseline += nearest["id"] == target
        if status == "Suggested":
            suggested += 1
            correct += ranked[0]["record"]["id"] == target
        total += 1
    return dict(groups=total, positives=present, suggested=suggested, correct=correct,
                top1=hits / present, nearest_day=baseline / present,
                precision=correct / max(1, suggested), recall=correct / present)
