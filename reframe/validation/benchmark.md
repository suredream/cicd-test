# Benchmark protocol
Fixed seed, 1,000 Skill Registry messages; 30 structured query runs after index warm-up.
Report p50/p95, cold index rebuild, no-change incremental sync, Python peak memory during query, platform and Python version. Target p95 <= 200 ms (spec §13); this is a local harness measurement, not production UI performance.
Value baseline: count selected vs golden positives, precision/recall, reviewed assets, pending results, reuse observations. No synthetic run proves human-time savings. Record actual human minutes and quality assessments in a separate real trial.
