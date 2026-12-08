# Attribution Desk: progress log

Times are Dubai time (UTC+4). Every Studio transaction is in the `examples/` record named below. Fictional
governments in the demo, tests and trap gallery; real governments only in the evaluation files. Research only.

## Tue 8 Dec 2026

- 11:16 Start. Read the proposal (research/ic-slot2-ideas-2026-12-08.md) and the binding review
  (research/review-ic-slot2-2026-12-08.md).
- 11:26-11:35 Fetch probes r1 to r3 on Studio (eval/records/fetch-probe-r*.json): which official government hosts
  Studio's validators can read, with plain GET and with the browser (details in eval/RESULTS-REAL.md).
- 11:40 Contract v0 (`contracts/attribution_desk.py`), engine tests, gallery (36 pages, labels checked against the
  code), real-statement set (24 items, text exactly as Studio fetched it).
- 11:41-11:43 Plumbing pilot on two unscored pages (examples/probe-pilot-t1.json, t2): readings and votes come back.
  One prompt line changed after t1 (DECLINES vs NO_ATTRIBUTION wording); t2 shows the same reading, since the pilot
  page itself says the investigation was completed.
- 11:43 Prompt frozen (`892fb14`, eval/FROZEN-PROMPT.json). 11:47 held-out specification and labelling guide
  committed; the main session started the independent held-out writer and real-set labellers A and B.
- 11:43-11:48 **Day-1 agreement test d1** (eval/records/probe-day1-d1.json, report probe-day1-d1-report.json): 8 real
  statements + 8 gallery traps, twice each, through the reading probe on Studio. Validator votes agreeing with the
  leader 88 of 105 (83.8%); leader reading identical in both rounds for 13 of 16 items (81.2%; traps 8 of 8, real 5 of
  8); transactions agreed 29 of 32 (90.6%). Gate (about 75%) passed on every measure, so "about this incident" stays
  in consensus and no fallback is needed. Splits: R01 ("a state" vs "a group a state directs", no agreement twice),
  R11 (refused once, recorded once 3-2), R19 (same reading, a 3-2 vote once); items are named in eval/RESULTS-REAL.md.
- 11:50 Gallery run e1 started (33 readings; the 3 lookalike URLs are refused by code before any reading).
- 11:50-12:04 Gallery e1 (36 of 36), held-out h1 (29 of 30; h26 a wrong record), real e1 (11 of 24 exact; 7 without
  agreement), all on the frozen prompt. Real-set labels A, B, C committed before the real run (`83a76c4`); held-out
  pages committed unopened with hashes before their run (`7c9bd17`).
- 12:05-12:20 Amendment 1 (code only; prompt text unchanged, hash checked): STATE and STATE_DIRECTED one class for
  agreement, document type leader-only, leader's whole reading re-checked by code. Re-runs (not held out): real e2
  19 of 21 attributions with the right core, 0 wrong; held-out h2 28 of 30; gallery e2 35 of 36 + 1 field difference.
- 12:05-12:25 Live runs l1 (contract before amendment 1) and l2 (final contract): `read_statement` on the live official
  URLs of the real-statement set (eval/records/). Two readings of one government's pages crashed GenVM's web
  module at the same minute (CONTRACT_ERROR, state rolled back) and the next transaction on each desk stayed PENDING;
  the runner now moves to a fresh desk after a stall and retries once.
- 12:18 Try contract deployed (fictional registry): 0x2E3E3D9309Bf8f2669437BE4ca1eB55676d45f65.
- 12:30-12:40 Mutation check: 146 of 146 caught (one equivalent mutant left out and named). 350 direct tests.
  `tools/verify.py`: every probe record matches the chain (206 transactions).
- 12:45-13:05 Live views failed on real-registry desks: Studio returned corrupted text on a second read of the long
  registry string in one call (offset 4352). Amendment 2: the registry is read once per call. Mutation re-run 146 of 146.
- 13:05-13:19 **Live run l3** on the final contract (one desk, no stalls): 20 of 21 attributions recorded with the right
  core reading, 0 wrong, 3 of 3 mismatched pairs refused; one page not served once (F_FETCH). Views work. Every live
  and probe record verified against the chain.
- 13:23 Try contract redeployed on the final code: 0xA81233156F394286C50E4d950e44415CcA650b40 (the 12:18 one is
  superseded).
- 17:41-17:44 (after the repo and Pages went live, HEAD `9aade36` pushed by the main session) **Story run s1** on the final
  contract, fictional only (examples/live-story-s1.json, check live-story-s1-check.json): desk
  0x9b9fC000d8c5DDF92E0C57985a9cb5927f3c78c2, cover (2023 wording) 0xdde53D54A120993deAd5B0f81F8d641B31a5a9eF, cover
  (2021 wording) 0xc97F4E769a76c435dd32F0Fe2C0e0ca988835F5d. 12 transactions, every one accepted 3 to 0, no stalls.
  Calder's "investigation under way" page refused (no attribution); the Lumen Isles' attribution recorded but the covers
  stay payable (their computers were not hit); Calder's attribution recorded, both covers pause (2023: state attribution
  on record; 2021: primary factor). The 2021 cover showed "insurer must prove" before any attribution, not "pending",
  because the run was on 8 Dec, 35 days after the 3 Nov incident and past its 30-day reasonable time.
- 21:45-21:58 Try-it click-through on the live Pages site, in a new browser tab: test account, faucet (20 test GEN),
  open incident T2FBFE41FAF (3 of 3 agreed), then the five read buttons: "investigation under way" refused (3 of 4);
  Calder's attribution recorded (3 of 3); lookalike site refused by the contract before any reading (4 of 4);
  withdrawal recorded (3 of 4) and the record showed "withdrew its attribution"; the Lumen Isles recorded (3 of 3) as
  not where the computers sit. Explorer links open. Fixes: timeline label spacing, "The Lumen Isles speak", no double
  brackets in the likelihood line, "Incident ... opened" after the create step, "Read request:" label (the lookalike
  page is refused before any reading), and a link to the live contract on the explorer. Old built assets removed.

## After the independent audit (verdict "ready after fixes"), Tue 8 Dec evening

- Phase 1, text and site: real companies, incidents and countries moved out of the README into eval/RESULTS-REAL.md
  (counts only in the README; the March 2026 medical-technology firm is never named, since the release does not name
  it; incident renamed MEDTECH2026; the labellers' free-text mention redacted); records of real-page runs moved to
  eval/records/. The public fictional "Ostmark" (a real historical name, with a copied agency name) replaced by the
  invented Republic of Orvanda in every public text (gallery version 2 pages under docs/gov/orvanda/; version 1 pages
  kept unchanged in eval/archive/gallery-v1/). Not-held-out labels on the real runs, the live run and the 19/21 tile;
  UK "almost certain" shown as about 95% to under 100%; ICD 203 checked against the signed directive; the example cover
  described as paused / not paused (never "payable"), with the 2021 clauses' withdrawal, "on its behalf", the example's
  own 30 days and the B versions stated; the website rewritten in plain words (developer details in fine print),
  320 px overflow and header-anchor offset fixed, `?contract=` guarded; kappa values and prior art added.
