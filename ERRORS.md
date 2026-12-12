# Development issue log · December 12, 2026

| Symptom | Response | Result |
|---|---|---|
| Original credentials in historical code | Replaced three assignments before first local commit | New project sanitized. Existing public history requires owner rotation |
| Legacy code references Lab6Code and a local browser driver | Preserved as an archive and isolated current dashboard dependencies | Original execution unverified |
| Newspaper markup changed and year missing | Added separate parser and explicit inferred year | Five of 80 archive cards rejected in the earlier baseline run |
| LAPD overlap and incomplete December records | Separate systems and print coverage dates | Open data limitation |
| Report 2604476 absent in earlier log | Retain unresolved status | Requires later matching log |
| Default browser executable missing | Used Qt Chromium in a local offscreen test process | Browser checks completed |
| Browser screenshot API timed out | Used the Qt window capture for visual checks | Reviewed four widths |
| Zoom controls obscured cells on phones | Moved controls below grid and simplified labels | Retested |
| Linked model unavailable | Restrict model output to allowed labels and test a mock | Live model evaluation pending |
| GitHub creation unavailable via connector | Created isolated local Git history and portable bundle | Resolved via GitHub sign-in and private repository creation |

The server writes handled validation and upstream errors to events.jsonl, ignored by Git. Each entry contains Unix time, a bounded event name and exception class. Prompts, case IDs and payloads are omitted. The client shows feed failures inline. Check the timestamp and the corresponding source URL before retrying a refresh. Preserve the last successful snapshot and record a new row here when changing behavior.

### Historical archive access · 2026-12-12
The direct Times archive request returned HTTP 403. The public archive and individual article pages were readable through search. Used a manually reviewed sample with explicit source links and kept automatic Times ingestion disabled in the dashboard.

### Section history · 2026-12-12
Tab changes originally replaced content without a history entry. Added section navigation and regression tests. A preview substitution initially affected a function declaration. Scoped the substitution to the initialization call and verified both builds.
