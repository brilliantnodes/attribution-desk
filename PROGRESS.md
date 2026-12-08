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
- 11:43 Prompt frozen (`892fb14`, eval/FROZEN-PROMPT.json). 11:47 held-out specification and labelling guide
  committed; the main session started the independent held-out writer and real-set labellers A and B.
- 11:43-11:48 **Day-1 agreement test d1** (examples/probe-day1-d1.json, report probe-day1-d1-report.json): 8 real
  statements + 8 gallery traps, twice each, through the reading probe on Studio. Validator votes agreeing with the
  leader 88 of 105 (83.8%); leader reading identical in both rounds for 13 of 16 items (81.2%; traps 8 of 8, real 5 of
  8); transactions agreed 29 of 32 (90.6%). Gate (about 75%) passed on every measure, so "about this incident" stays
  in consensus and no fallback is needed. Splits: R01 (UK on WannaCry: "North Korean actors known as the Lazarus
  Group": STATE vs STATE_DIRECTED, no agreement twice), R11 (US DOJ on the medtech firm: refused once, recorded once
  as STATE/IR/DESCRIBED 3-2), R19 (same reading, a 3-2 vote once).
- 11:50 Gallery run e1 started (33 readings; the 3 lookalike URLs are refused by code before any reading).
