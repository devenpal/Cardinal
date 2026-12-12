"""Run the pipeline and publish a self-contained, local review workspace."""
import argparse
import hashlib
import json
import sqlite3
from pathlib import Path

import linkage
import sources


def publish(data, model, directory, demo=False):
    articles, events, rejected = data
    by_day = linkage.index(events)
    rows = []
    for article in articles:
        status, matches = linkage.rank(model, article, by_day)
        rows.append(dict(article=article, status=status, matches=matches[:5], count=len(matches)))
    payload = json.dumps(dict(demo=demo, rows=rows, features=linkage.FEATURES, rejected=rejected,
                              events=len(events)), default=str, sort_keys=True)
    run = hashlib.sha256(payload.encode()).hexdigest()[:16]
    template = Path(__file__).with_name("review.html").read_text(encoding="utf-8")
    directory.mkdir(exist_ok=True, parents=True)
    with sqlite3.connect(directory / "runs.sqlite") as db:
        db.execute("CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, created TEXT, data TEXT)")
        db.execute("INSERT OR IGNORE INTO runs VALUES (?,CURRENT_TIMESTAMP,?)", (run, payload))
    output = directory / "index.html"
    output.write_text(template.replace("__RUN__", run).replace("__PAYLOAD__", payload.replace("<", "\\u003c")),
                      encoding="utf-8")
    return output


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("mode", choices=["demo", "evaluate", "ingest"])
    cli.add_argument("--html", type=Path)
    cli.add_argument("--csv", type=Path)
    cli.add_argument("--out", type=Path)
    args = cli.parse_args()
    fitted = linkage.train()
    if args.mode == "evaluate":
        print(json.dumps(linkage.evaluate(fitted), indent=2))
    else:
        data = sources.demo() if args.mode == "demo" else sources.load(args.html, args.csv)
        print(publish(data, fitted, args.out or Path("out") / args.mode, args.mode == "demo").resolve().as_uri())
