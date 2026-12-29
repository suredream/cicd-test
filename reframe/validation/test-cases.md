# Test-first acceptance cases
The harness tests fixtures and simulation behavior, not the future product. Product adapters will later run the same golden contracts independently.

| ID | Case | Explicit expected result |
|---|---|---|
| C01 | Same seed and count | byte-identical fixture files |
| C02 | Missing closure contract / invalid status | validation rejects |
| C03 | Markdown unknown field | retained through processing |
| C04 | Changed/deleted Markdown | incremental index matches full rebuild |
| C05 | Golden query and manual overrides | exact independent ID sets, exclusion wins |
| C06 | Malformed query / unknown field | reject, never partially apply |
| C07 | Drop / restore | original file retained; status restored |
| C08 | Selection drift or tampered package | reject before execution |
| C09 | Full package no optional resources | text self-contained; immutable hash |
| C10 | Repeated result / conflicting duplicate | one import; conflicting content rejected |
| C11 | Partial/failed or missing evidence | cannot accept task |
| C12 | Human accept then explicit asset approval | only reviewed sources close; asset has evidence |
| C13 | Feedback and reuse | report observed counts, no invented benefit |
| C14 | Supervisor | detects stale open/unreviewed, budget and duplicate source |
| C15 | Negative control | wrong expected ID / tampered payload triggers failure |
| C16 | 1,000 messages | record p95, sync/rebuild, memory; no hardware-independent claim |
