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
  (counts only in the README; the March 2026 medical-technology firm is not named in the README, the site or the
  results tables, since the release does not name it; incident renamed MEDTECH2026; the labellers' free-text mention
  redacted; run records made before the rename, the note in eval/real-set.json and the Studio transactions keep the
  earlier working id, which named the firm, as frozen records); records of real-page runs moved to
  eval/records/. The public fictional "Ostmark" (a real historical name, with a copied agency name) replaced by the
  invented Republic of Orvanda in every public text (gallery version 2 pages under docs/gov/orvanda/; version 1 pages
  kept unchanged in eval/archive/gallery-v1/). Not-held-out labels on the real runs, the live run and the 19/21 tile;
  UK "almost certain" shown as about 95% to under 100%; ICD 203 checked against the signed directive; the example cover
  described as paused / not paused (never "payable"), with the 2021 clauses' withdrawal, "on its behalf", the example's
  own 30 days and the B versions stated; the website rewritten in plain words (developer details in fine print),
  320 px overflow and header-anchor offset fixed, `?contract=` guarded; kappa values and prior art added.
- Phase 2, amendment 3 (code), committed `0fc183b` at 19:09 UTC: withdrawals that add "the investigation continues"
  are recorded; hedged and negated attribution sentences refused (Q_HEDGED); address variants share one cooldown;
  duplicates judged per government at any address; 50 statements per incident per government, withdrawals always
  recorded (N_CAP); incident text checked and fenced; tripwire narrowed to text that addresses a reader; views by the
  date on the statement (`attribution_status_issued`, `attribution_statuses_issued`). 437 direct tests; mutation
  191 of 191 (run in the background with nohup, resumable with `--resume LOG`). Contract sha256 962b0413…, cover
  e2ca0846…, probe 35ca4efc….
- 19:10-19:16 Story s2 (desk 0xAC7eF571090820B7f57ff104EF02552e7696A6AE, covers 0x1c01635419193f82484a35f74FE0E20ca5E4D96B
  and 0x293533C36E13a2C295CCd88144b182B9131A2e62): 18 transactions, all 3 to 0. Try contract t4
  0x8781d10c784602a023baE5bE96A57f7442cfeA28. Long-registry cover run b1 (desk 0x66f39a1729d08cbE82697F3ABbB711BD8B838a02,
  cover 0x80b472f145f69a6984F705C3e1407119EaDc1236; stored registry 11,021 bytes): paused after the attribution, every
  view answered. The 8 Dec 17:45 click-through rebuilt from the chain as examples/live-try-t3.json.
- 19:24-19:26 Click-through on the live page against try contract t4 (new browser tab, closed after): incident opened,
  attribution recorded, withdrawal recorded as a withdrawal, "investigation under way" refused; all 3 of 3
  (examples/live-try-t4-clickthrough.json). No console errors.
- 19:20-19:43 Re-runs on the amended contract: gallery v2 e3 35 of 36 (g35 recorded as "declines", 3 to 2), held-out
  h3 29 of 30 (h26), live real l4 17 of 21 (not held out).
- Phase 3, fresh held-out set: pages found and fetched on Studio (fetch only, 11 candidates dropped as unreadable),
  frozen at 19:19 (`c5c7128`); labels A and B by two separate passes committed at 19:27 (`5fe6691`), agreement at 19:28
  (`ede1875`); read once 19:44-19:57 (one gateway error at 19:50 before F08 was sent; the same run resumed, nothing read
  twice). Result: 0 wrong records, 7 of 12 expected records right, 3 of 3 refusals, 5 missed.


## After the final independent check (verdict "ready after small fixes"), Wed 9 Dec

- Phase 1, wording: the negation claim narrowed to what the code checks (a sentence whose own likelihood or confidence
  words are negated or below even odds), other negations left to the AI readers and listed in Limits; Limits and
  DESIGN lines for a same-day withdrawal recorded before the attribution and for a page read two ways; "never named"
  corrected (the earlier working id survives in frozen records under eval/); fresh set described as 8 governments,
  2 also in the first set, with the incidents written after seeing the pages; the withdrawal evidence on Studio
  corrected (g15 has no "investigation continues" clause); headline tile "7 of 12 expected records (10 attributions,
  2 refusals to attribute)"; tools/make_fresh.py moved to eval/fresh/ (same bytes; FROZEN.json keeps the old path);
  clause naming on the site; plain words for every refusal code in try-it; DESIGN lines on the 2021 cover and
  withdrawals, the cooldown and the creator-text check; note that pre-8-Dec records use the retired name Ostmark.
- Phase 2, amendment 4 (code only; prompt unchanged), committed `52b936c`: negation after the likelihood word, denying
  words, comma parentheses, hedges, denials and German/French/Dutch negation refused; withdrawals apply last on their
  day; a day whose statements disagree on who is blamed is CONTESTED (no attribution in force); the example cover
  treats CONTESTED as not paused (2023) and silent (2021); creator text refuses the answer's field names and
  declarative rules, and "=" in names; get_rules publishes the word lists. Offline re-check of every earlier recorded
  reading with the new rules (tools/recheck_rules.py): 0 of 178 would be refused, no position changes, so the fresh
  held-out result (run on amendment 3) would not change. 493 tests; the auditor's 14 mutants added to tools/mutate.py.
- 11:56-12:08 UTC on Studio: story s3 (desk 0x77A920561DF3Bc43E7bfC78943A0e7123814FDf3, covers
  0x6F2a11DaC41e143B4dFA872142484Cf934dD696e and 0xD7aB68216497C160164D2c85bFbEca1fc124DDb1), every call agreed; try
  contract t5 0x8F5F326A81DDDEB369C44E8B057DE3Ca21b72c2a, where a fictional withdrawal that adds "the investigation
  continues" was recorded as a withdrawal (3 of 3); gallery v2 e4 35 of 36 (g35 again); held-out h4 29 of 30 exact,
  30 of 30 right main answer, 0 wrong records (h26 refused this time). All verified on chain.
- Full mutation run on amendment 4 (background, nohup; the first attempt was stopped and restarted after one earlier
  test was rewritten, see REVIEWS F11): 223 of 223 caught (204 desk, 19 cover). README, DESIGN, REVIEWS section 3,
  RESULTS-REAL (fresh run was on amendment 3; offline re-check unchanged), site tiles and screenshots updated.

## Portal rejection and fix, Wed 16 Dec

- 12:35 UTC portal steward rejected the entry: a second explicit withdrawal turned WITHDRAWN into DECLINED.
- Fixed in `_apply`/`position`; two independent checks found four more cases of the same family (all already in the
  13 Dec version); all fixed (REVIEWS section 4). 504 tests, 239 of 239 mutants caught. New fictional page
  `docs/gov/calder/notes/2026-12-10-lantern-withdrawal-reaffirmed.html`; try contract run t6 on Studio.

## Portal rejection and fix, Thu 17 Dec

- 08:41 UTC portal steward rejected the 16 Dec resubmission: a validator reading "a group a state directs" accepted a
  leader's "a state" (amendment 1 compared only the class).
- Amendment 5: every stored field compared, the verdict's sub-type and the document type included. Try run t7 on Studio
  (21:22 UTC, desk 0x51a673AE45dd97dE4664cc997AfBAe9f5f05FB7C) agreed on the steward's page as STATE_DIRECTED, 3 of 3.
- Independent check of the fix (separate agent): same-state sub-type splits now give
  ATTRIBUTED_TO_STATE_OR_STATE_DIRECTED_GROUP instead of CONTESTED (the cover stays paused); named carry-over across a
  sub-type refinement; leader-only fields bounded; tests and mutants for every changed comparison (REVIEWS section 5).
- A real-page run l5 was started at 21:25 UTC on the first fix and stopped before any reading, because a comment in the
  contract then changed; its record was discarded and the run was made again on the final file.
- Final file on Studio: try t8 (desk 0xF083b7307AFb0e92307d793141fB29Cc0EB592f8), story s4, real-page run l5; demo page
  points at t8. 537 tests; mutation 257 of 257.
- l5 result (21:46 to 21:58 UTC, desk 0xd4e61dab827253510D7E9863A3D193a82A0b572e): 11 of 21 attributions with the
  right main answer, 0 wrong records, 8 with no agreement, R17 GenVM web-module error (not retried by the rule), R20
  page not served; records checked against the chain (`tools/verify.py`).

