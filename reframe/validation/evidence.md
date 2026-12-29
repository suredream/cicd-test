# Local verification evidence (2026-12-29) — Session-centric v0.2
Environment: Linux x86_64, Python 3.12.16. Synthetic only.

- `python -m unittest discover -v`: 29/29 tests passed (previous harness: 20). G0 6, G1 4, G2 7, G3 12. G3 includes 5 independent golden Session cases.
- `python -m harness.cli dataset-evaluate`: 7/7 exact golden query cases, precision 1.0, recall 1.0 on the eight-record golden dataset.
- `python -m harness.cli scenario`: 100 initial messages, 2 selected, 1 closed accepted Session, 1 derived result Message, 1 asset reference, 1 reuse observation; zero unreviewed/open Sessions, original source task status unchanged.
- CLI smoke test: seed, db-init, select, compose, start, mock-result, receive, review, close, publish-result, asset, save/load Recipe, compose second Session; two distinct Sessions, one closed and one prepared, zero unreviewed, exactly three files in closed Session, no independent Package/Run/Result/Review directories.
- Benchmark: 1,000 messages, average 2,027 bytes; 30 warm queries; p50 82.38 ms, p95 117.19 ms (tracemalloc), full sync plus query p95 93.83 ms (without tracing), rebuild 133.05 ms, no-change sync 32.55 ms. Target <=200 ms met in this run.
- G0–G3 automatic evidence passes, **human sign-off pending**; G4–G6 incomplete. No production feature development or actual Agent execution authorized by these results.
- just executable unavailable, Python equivalents tested; just recipe execution unverified. Legacy runtime is refused rather than silently migrated; use a fresh synthetic root. In-place retry, crash recovery, and real handoff are deferred.
