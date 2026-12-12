# Cardinal | Five miles around USC

A single, evolving campus safety research app by Deven Panchal. It builds on [Crime Scraper](https://github.com/devenpal/WebScraping) and has no affiliation with USC. Use [USC DPS](https://dps.usc.edu/alerts/) for current guidance.

[One-page PDF](Cardinal-Brief.pdf) · [Watch the 60-second demo](Cardinal-Demo.mp4) · [Open private dashboard](https://cardinal-usc.devenpanchal-s.chatgpt.site/) · [Evidence and methods](METHODOLOGY.md)

## Homicide analysis

Open **Homicides** to compare annual LAPD totals, then select a bar to explore the map. The fixed [historical comparison](METHODOLOGY.md#homicide-comparison) covers 16 LAPD rows and nine selected LA Times entries in late 2023. Six candidates agree on four fields, three need review and seven rows have no pair in the sample. Open any row for evidence and its grid square. These are tentative links. The video covers the original six tabs.

## What the data shows

USC recorded **84 fewer on-campus motor vehicle theft reports** in 2025 than in 2024, a 30.2% decline. The [annual report](https://dps.usc.edu/wp-content/uploads/2026/09/2026-Annual-Security-and-Fire-Safety-Report.pdf) includes some scooters and bikes. It cannot explain the decline. The broader [LAPD series](https://data.lacity.org/d/k7nn-b2ep) counts offense rows across a five-mile radius. Adding the two series could double count events.

[![Five-mile street map, on-campus motor vehicle theft reports from 2023 to 2025 and evaluation results](docs/overview.jpg)](Cardinal-Brief.pdf)

## What works and what remains

| Area | Implemented | Limit |
| --- | --- | --- |
| Explore | Street layer, zoom, radius, square selection, annual filters, monthly chart and up to ten detail rows | Five categories. Partial 2024 feeds and incomplete 2026. |
| Verify | Six reconciled city totals, linked USC warnings, daily log and Clery figures | One USC warning matched a log entry. No incident-level USC to LAPD verification. The separate Times comparison is exploratory. |
| Evaluate policy | Four pilot proposals and [reconviction cohort code](cohorts.py) | No linked judge, sentence and follow-up records. No causal finding about sentencing. |
| Ask | Selection-aware answers and optional local model routing | Hosted app uses rules and a dated snapshot. Local model tests used mocks. Refresh requires the Python service. |
| Test | [Browser, pipeline, defensive and synthetic linkage checks](QUALITY.md) | No independent penetration test or live-model red-team evaluation. Viewport tests do not establish physical device coverage. |

## Open the dashboard

Open Cardinal.html from the download, or run the following from the repository root with Python 3.12.

```sh
python build.py
python server.py
```

Visit [the local app](http://127.0.0.1:8877/). The server renders the current data files. Run the build again after a refresh to update the portable HTML. Desktop and mobile layouts share the same code. Opening a downloaded file in a previewer that disables JavaScript will not run the app. Use a browser. Do not expose the development server to the internet.

Select a cell, change the year, compare the separate 2024 systems and open a linked query. Tap + to see more counts. Drag after zooming. Reset recenters the map. City street geometry is embedded by default. Toggle the crime overlay to inspect roads. The report button requests the ten most recent offense rows, restricted to category and day. The default radius and northeast campus cell have saved samples for offline use. Other selections need city connectivity.

The **Ask** tab answers questions about the selected filters. Try “Which categories lead?” or “What campus figures are available?” The default is deterministic. To use a local Ollama model already installed and running on port 11434, launch the server with CARDINAL_MODEL set to that model's name. The model classifies a live question into an allowed intent. The app calculates numbers and supplies links. Unsupported outputs are discarded. No generative narrative or arbitrary database access. The model path was contract-tested with mocks only.

## Project record

- [Source choices and reasoning](METHODOLOGY.md)
- [Milestones](CHANGELOG.md) and [error log](ERRORS.md)
- [Evaluation and defensive testing](QUALITY.md)
- [2023 baseline](original/README.md)

The first code commit preserves the sanitized original. The first extension preserved extraction and human review in crime.py. Its demo uses synthetic data. The campus dashboard uses aggregate official data independently so speculative matches never inflate totals. Run the historical experiment with pip install -r requirements-ai.txt followed by python crime.py evaluate. The dashboard has no third-party Python dependencies. Read original/requirements.txt for historical reference only.

## Next iteration

Validate independent incident links with approved data, replace the manually curated USC snapshot with a monitored publisher feed, test model behavior on real questions and audit production hosting before public deployment. Keep changes on main with a dated changelog and a test receipt. Do not commit local cases, prompts or credentials.
