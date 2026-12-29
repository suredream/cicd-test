# Local verification evidence (2026-12-29)
Environment: Linux x86_64, Python 3.12.16. Synthetic only; no dependencies installed.

- `python -m unittest discover -v`: 20 tests passed.
- `python -m harness.cli dataset-evaluate`: 7/7 exact golden cases, precision 1.0, recall 1.0 on the eight-record golden dataset only.
- `python -m harness.cli scenario`: 100 initial messages, 2 selected, 1 imported result (replay ignored), 1 accepted review, 1 synthetic asset, 1 reuse observation, zero unreviewed results.
- `python -m harness.cli benchmark`: 1,000 records, 2,027 average bytes, 30 warm structured queries; p50 63.68 ms, p95 112.39 ms (under tracemalloc); full sync plus query p95 85.72 ms (without tracemalloc); rebuild 87.79 ms, no-change sync 17.36 ms, Python peak 4,532,075 bytes during traced queries. Target met on this run, not a production SLA.
- G0–G3 automated suites pass; no human approval. G4–G6 incomplete.
- just executable unavailable in this executor. Python equivalents tested; just recipe execution unverified.

These measured figures describe one local run, not a guarantee. G0/G1 human approval remains required before actual feature development.
