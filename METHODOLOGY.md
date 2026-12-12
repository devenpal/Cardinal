# Evidence and design decisions

## What does the map count?

The unit is an offense row in an LAPD dataset. Multiple rows may describe one event. These counts cannot measure the number of unique victims, offending individuals, crimes known to every agency, or an individual's risk. The five-mile study area around approximate USC University Park center (34.0222, −118.2851) crosses reporting jurisdictions. The city source misses other jurisdictions even inside the circle.

For reproducibility, data/campus.json includes the four exact aggregate URLs. All four were retrieved December 12, 2026. For each occurrence from January 1, 2023 through December 12, 2026 inclusive, calculate east miles as (longitude + 118.2851) × 57.25, north miles as (latitude − 34.0222) × 69.1. Keep squared distances ≤ 25. This local planar approximation is adequate for neighborhood summaries. Rounded source coordinates, missing geocodes and the approximate center affect edges. Floor both offsets into one-mile bins. Partial edge cells have less area. The data retain a maximum occurrence date by group and exclude addresses and personal identifiers.

[Legacy records](https://data.lacity.org/d/2nrs-mtv8) use lat and lon. [NIBRS](https://data.lacity.org/d/k7nn-b2ep) uses hundred-block coordinates. The system transition began in March 2024. Occurrence dates can predate entry. Display the legacy feed for 2023 and NIBRS for 2025 onward. The 70 NIBRS backfill rows in 2023 appear only in verification. Show either partial series for 2024 with a toggle. Do not sum them or treat them as a full-year estimate. The latest selected 2026 occurrence is November 28. Later dates are unknown.

| Display | Legacy | NIBRS |
|---|---|---|
| Robbery | 210 | 120 |
| Burglary | 310 | 220 |
| Motor vehicle theft | 510 | 240 |
| Aggravated assault | 230 | 13A |
| Homicide | 110 | 09A |

These are selected codes, not a complete crosswalk. Other legacy attempts and specialized codes are omitted. A darker cell means more rows under the current filters. Square-root scaling and a changing maximum make sparse cells easier to see. Compare printed totals across views. The monthly chart always covers all five categories and the full radius. Neighborhood names provide orientation only. No exact pins or addresses. The map embeds the [Los Angeles City street service](https://maps.lacity.org/arcgis/rest/services/Core/Master_street/MapServer) layers 4, 5 and 7, sampled on December 12, 2026 in WGS84. The same projection places roads and count cells. Minor streets, major streets and freeway paths are pre-rendered with bake.py (Pillow) from data/streets.svg. Label anchors follow selected major-road segments. Coverage can be sparse outside city limits.

## Verification is layered

1. Independently request monthly totals and area-category totals from each city feed. All six feed-year sums reconciled. This checks transformations within a source, not external truth. Fail closed on invalid ranges, duplicate grouping keys, inconsistent totals or a regressing latest date.
2. Compare [USC notices](https://dps.usc.edu/category/alerts/timely-warnings/) with the [rolling log](https://dps.usc.edu/alerts/log/). A [Nov 3 notice](https://dps.usc.edu/2026/11/03/aggravated-assault-32/) matched report 2604240 in the [Nov 18 archive](https://dps.usc.edu/wp-content/uploads/2026/11/60daycfl111826.pdf). One [Nov 19 notice](https://dps.usc.edu/2026/11/19/burglary-56/) was unresolved against the earlier archive. This tiny check does not estimate recall. USC warnings are selective and may cover other campus locations. The five linked notices are a frozen editorial selection.
3. Transcribe the UPC **Total On Campus** column from the [2026 annual security report](https://dps.usc.edu/wp-content/uploads/2026/09/2026-Annual-Security-and-Fire-Safety-Report.pdf). Housing is a subset. Clery and LAPD classify vehicles and geography differently. The independent campus series is contextual. No row-level match to LAPD was verified. The [LA Times archive](https://homicide.latimes.com/) ends in 2023 and cannot supply current alerts.

## What policy analysis can support

The Policy panel connects observed changes to proposed pilots, responsible offices and measurable outcomes. Do not infer that changes in police activity, administrative rules or sentences caused changes in reports. Compare exposure-adjusted outcomes using pre-registered periods and suitable comparison groups. Request student input, include uncertainty and consider reporting behavior.

The [CDCR research definition](https://www.cdcr.ca.gov/research/recidivism-reports/reports/) motivates three-year reconviction after release. Arrest is a different endpoint. With approved pseudonymous data outside this repo, run python cohorts.py /path/to/private.csv YYYY-MM-DD. Fields are person, judge_code, charge_band, prior_band, plea, term_band, release, complete, reconviction. Use one index case per person, ISO dates, complete=1 for full surveillance and blank reconviction only for confirmed absence. Only strata with at least 30 observations appear. The threshold is a project choice and cannot guarantee privacy. Do not publish without disclosure review. The script provides descriptive comparisons only. No linked LA adjudication cohort was available. No named judge or defendant finding follows from this work.

## Homicide comparison

The chart uses the same five-mile LAPD totals as the map, regardless of its current filters. Select a bar to reset the map to that system, year and offense. Code 110 and NIBRS 09A come from different systems. This comparison never adds newspaper records to the totals.

The historical review uses a fixed window from November 27 through December 29, 2023. December 29 is the last date covered by the [LA Times Homicide Report](https://homicide.latimes.com/). The lower bound is the earliest date on its first archive page when reviewed on December 12, 2026. We chose nine adult entries from that page with recognizable local street references for an illustrative audit. This selection favors agreement. It cannot measure citywide coverage or model accuracy. Source links may identify individuals. No names or exact addresses are displayed in the app.

[Rebuild script](homicide.py) uses the original project's police adapter and street normalizer. It filters the [city feed](https://data.lacity.org/d/2nrs-mtv8) to code 110 in the study circle. Each LAPD row is compared with all nine manually transcribed archive entries. A candidate requires the same calendar date and primary street after removing cardinal directions and common street suffixes. For intersections we use the first street. Different streets can normalize to the same text. Death can occur after an incident. These choices can introduce both false positives and missed pairs.

Each agreement contributes one point out of four across occurrence versus death date, primary street, hundred block and age. Missing or conflicting values add nothing. Six pairs agreed on all four. Three lacked comparable block numbers. Seven city rows had no qualifying candidate in this sample. No shared case identifier establishes identity. The score is descriptive, separate from the synthetic classifier in linkage.py. Ambiguous or reused links stop the rebuild.

To update the historical audit, install requirements-ai.txt and run `python homicide.py` or pass a saved city JSON export as its argument. Review source changes before committing. Then run `python build.py` and the checks in [QUALITY.md](QUALITY.md). The local refresh button updates the city series only. The hosted dashboard requires a separate deployment after changes.
