# Evaluation receipt · December 12, 2026

| Check | Result | Scope |
|---|---:|---|
| Python | 29/29 | 11 baseline, 6 campus, 8 defensive methods, 4 homicide checks |
| Browser | 80/80 | 20 assertions at each of four widths |
| Monthly vs spatial totals | 6/6 | Same-source reconciliation |
| Intent examples | 11/11 | Local rules, included in browser checks |
| Synthetic top rank | 296/310 | True match present |
| Synthetic suggestions correct | 202/206 | Four false suggestions |
| Synthetic recall | 202/310 | Accepted true matches |
| Date-only baseline | 43.9% | True match present |

## Performance

60 year switches per viewport in one local Qt Chromium process per run. Each sample includes JavaScript and forced layout. Network, painting and model latency are excluded. Values are descriptive and machine dependent.

| Width | Median ms | p95 ms |
|---:|---:|---:|
| 320 | 9.94 | 14.38 |
| 390 | 9.58 | 14.24 |
| 768 | 7.11 | 14.76 |
| 1250 | 9.40 | 15.50 |

The UI suite exercises map controls, navigation, selection, partial feed switching, filters, content widths, question handling, source domain checks and the local HTTP service. Visual inspection covered representative rendered maps, typography and spacing. These are simulated widths, not physical iOS or Android devices. Link checks cover URL structure and sampled source retrieval. External availability may change.

## Defensive scope

Tested local request validation, rejected hosts and origins, bounded input, ten-row limit, unknown model responses and refusal to infer individual culpability. Six adverse prompts cover unsupported claims. The tests use fixtures and localhost. They are not an independent penetration test, live model red-team exercise, production security clearance or a throughput guarantee. No third-party systems were probed.

## Reproduction

Run in the project directory with Python 3.12, requirements-ai.txt installed and Node available.

```sh
python -m unittest discover -s tests -v
python crime.py demo
node tests/review.cjs
python crime.py evaluate
python build.py
python server.py
```

For browser tests install websockets with its sync API. Open the local dashboard in a dedicated single-tab Chromium test instance with local CDP on 9331, no CARDINAL_MODEL, and set window content width to the test width. Run WIDTH=390 python tests/ui.py and repeat for 320, 768 and 1250. Test only the local app. The simulated linkage benchmark uses a separate random seed and different street names but shared assumptions. No real-world accuracy claim is made.

## Homicides tab · December 12, 2026

Run `python tests/homicide_ui.py` after building, with Playwright and Chromium installed. Set CHROMIUM_PATH if using a system executable. Passed at widths 320, 390, 768, 860 and 1250. Checked pagination, all three status filters, source link counts, horizontal fit, square navigation and all five chart-to-map totals. All 16 city links returned one matching occurrence date at retrieval. The nine archive pages were reviewed separately. These checks verify the implementation, not the truth of proposed links.

## Navigation audit · 2026-12-12

Run `python tests/navigation_ui.py` with the same Playwright setup. Passed at 320, 390, 768, 860 and 1250 px. Covered seven section routes, browser Back and Forward, the return from a homicide map square, pagination, an open review record, map settings, Ask cross-links and a simulated new-tab launch. The 50 unique HTTPS destinations sampled separately included the default year and feed queries. Forty returned HTTP 200. Ten LA Times destinations returned 403 to direct automated retrieval but were readable via web search. A successful HTTP response cannot guarantee future availability. The phone URI was checked without dialing.
