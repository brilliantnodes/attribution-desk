# Attribution Desk: progress log

Times are Dubai time (UTC+4). Every Studio transaction is in the `examples/` record named below. Fictional
governments in the demo, tests and trap gallery; real governments only in the evaluation files. Research only.

## Tue 8 Dec 2026

- 11:16 Start. Read the proposal (research/ic-slot2-ideas-2026-12-08.md) and the binding review
  (research/review-ic-slot2-2026-12-08.md).
- 11:26-11:27 Fetch probe r1 on Studio (examples/fetch-probe-r1.json): gov.uk reachable with plain GET; justice.gov
  answers GET with an empty page except one release; fbi.gov 403. 11:35 probe r2 (render): justice.gov and the FBI
  Colonial Pipeline statement readable with render. Probe r3: corrected gov.uk slug for the 2021 Exchange statement.
- 11:40 Contract v0 (`contracts/attribution_desk.py`), engine tests, gallery (36 pages, labels checked against the
  code), real-statement set (24 items, text exactly as Studio fetched it).
- 11:41-11:43 Plumbing pilot on two unscored pages (examples/probe-pilot-t1.json, t2): readings and votes come back.
  One prompt line changed after t1 (DECLINES vs NO_ATTRIBUTION wording); t2 shows the same reading, since the pilot
  page itself says the investigation was completed.
