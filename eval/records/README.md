# Evaluation records with real governments

Raw Studio records for the runs that read real official statements (fetch probes, the Day-1 test, the real-statement
runs e1 and e2, the live runs l1 to l4, and the fresh held-out run f1), with their score and on-chain check files. They name real governments and
real incidents and are kept here, under `eval/`, rather than with the fictional records in `examples/`. Results in
plain words: [../RESULTS-REAL.md](../RESULTS-REAL.md).

These files are kept exactly as written during the runs. Records made before 8 Dec 2026 (evening) use a working
incident name for the March 2026 medical-technology case that the government release itself does not use; the
incident was renamed `MEDTECH2026` after the audit, and no result depends on the name.

`tools/make_fresh.py`, named in `eval/fresh/FROZEN.json`, now lives at `eval/fresh/make_fresh.py` (same bytes, sha256
b509dbe1…), because it names real governments and incidents. FROZEN.json is frozen and keeps the old path. The script
finds the repository root from its own location, so to re-run it, copy it back to `tools/` first.

The fresh held-out run is `live-fresh-f1.json` (with its scores against labels A and B and its on-chain check), and the
amended-contract live run on the first set is `live-real-l4.json`.
