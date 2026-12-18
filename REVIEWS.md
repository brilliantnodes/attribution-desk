# Reviews

## 1. Design review before building (8 Dec 2026)

An independent review of the shortlist (kept outside this repository) set the conditions this build follows: anchor on
the 2023 Lloyd's-compliant wording (LMA5564A to 5567A) and offer the 2021 timing rules only as a labelled optional
profile; keep likelihood words, confidence and "stated as fact" as separate fields and never turn confidence into a
probability; model the status per state where affected computers physically sit, named `attribution_status`; make
"is this an official source?" a code check on the URL; correct the facts of the motivating real case (dates, what the government release does and does not name; details in
eval/RESULTS-REAL.md); cyber insurance already exists on GenLayer; Munich Re as the primary source; credit prior art; freeze the prompt before held-out traps written by a separate
agent; independent labels for real statements; a Day-1 agreement gate of about 75%; fictional countries in all public
media.

## 2. Independent audit (8 Dec 2026): "ready after fixes"

An independent auditor re-ran the tests and the mutation check, recomputed every score from the raw rows and label
files, spot-checked transactions and views on chain, checked ICD 203 and the UK yardstick against the primary texts,
checked the insurance wording, and reviewed the site. The full report is kept outside this repository. Every finding
and what changed:

**High**
* **H1. Real names outside `eval/`, including a victim the government release does not name.** Real countries,
  agencies, companies and incidents now appear only in [eval/RESULTS-REAL.md](eval/RESULTS-REAL.md) and the eval data
  files; the README gives counts. The March 2026 medical-technology firm is not named in the README, the site or the
  results tables (incident MEDTECH2026); the labellers' free-text mention was redacted. Run records made before the
  rename (eval/records/live-real-l1 to l3, probe-real-e1), the note in eval/real-set.json and the matching Studio
  transactions keep the earlier working id, which named the firm; they are frozen records (eval/real-set.json's hash is
  pinned in a later run record) and cannot be changed. Records of runs on real pages moved to eval/records/.
* **H2. A withdrawal that adds "the investigation continues" was refused, so a stale attribution kept covers paused.**
  Fixed in code (amendment 3): the prompt counts such a withdrawal as DECLINES with retracts, and a reading of
  NO_ATTRIBUTION that sets retracts is recorded as DECLINES. Tests in tests/direct/test_amendment3.py cover the
  "investigation continues" case; on Studio a plain withdrawal page (g15, without that clause) was recorded as a
  withdrawal in the try-it click-through (examples/live-try-t4-clickthrough.json). The exact H2 page has not been read
  live.
* **H3. The story and README described `as_of` as the statement's date; the contract uses recording time.** New views
  `attribution_status_issued` and `attribution_statuses_issued` answer by the date on the statement; the README, the
  site and DESIGN say which view does what. Story run s2 shows both (examples/live-story-s2.json).

**Medium**
* **M1. Address variants got past the duplicate check and the cooldown; a full incident could block a withdrawal.**
  Variants (case, trailing slash, percent-encoded ordinary characters) share one cooldown key; a duplicate is the same
  reading from the same government at any address; the per-incident cap became 50 statements per government, checked
  after the reading, and a withdrawal is always recorded (N_CAP).
* **M2. Negation and low likelihood broke the likelihood and confidence fields.** An attribution sentence whose
  likelihood word is at or below even odds, or whose own likelihood or confidence words are negated, is refused
  (Q_HEDGED); other negations ("very likely did not") are left to the validators.
  Negation is seen up to five words before a term in the same clause, or "not" right after it; the limits are stated in
  DESIGN and the README.
* **M3. The cover said "PAYABLE", and the clause framing had three errors.** Outcomes are now PAUSED / NOT_PAUSED with
  the words "the insurer may still prove it on other evidence"; the README and DESIGN say the LMA withdrew the 2021
  clauses in January 2023, quote "on its behalf", mark 30 days as the example's own number and note that the B versions
  have no attribution clause.
* **M4. "Ostmark" is a real historical name, with a copied agency name.** Replaced in every public text by the
  invented Republic of Orvanda (gallery version 2 pages); version 1 pages are kept unchanged in eval/archive/.
* **M5. Redirects and render-mode text get around two defences.** Disclosed in DESIGN (threat model) and the README
  Limits; registry deployers are told to list only prefixes without redirectors.
* **M6. The incident creator's text went into the prompt unchecked.** The names and description are refused if they
  contain obvious instructions (the tripwire plus a list of instruction words; no "=" in the description) and are
  fenced in the prompt like page text. Declarative phrasing can get past the word list, so the fence and the code
  checks are the defence, and consumers must pin the creator.
* **M7. Jargon on the website.** Rewritten in plain words; function calls and protocol terms moved to fine print.
* **M8. The evaluation framing overstated what was held out.** The real-statement runs e2 and l3 and their tile are
  labelled "not held out", and the README says the real pages predate the prompt freeze. A fresh held-out set of real
  statements was then collected, frozen, labelled by two separate passes and read once (below).
* **M9. Probability displays did not match the published scales.** The UK "almost certain" is shown as about 95% to
  under 100%; each recorded band carries its words (`band_text`); ICD 203 was checked against the signed directive and
  gained "remote" (1-5%).

**Low**
* **L1. The tripwire refused honest pages.** It now trips only on text that speaks to an AI reader or validator.
* **L2. The cover was not tried against a long registry on Studio.** Run bigcover b1: an 11,021-byte stored registry;
  the cover paused after the attribution and every view answered (examples/live-bigcover-b1.json); a direct test too.
* **L3.** `?contract=` is guarded with a warning. **L4.** Mobile layout and anchor offset fixed. **L5.** "13 of 13
  expected records (10 attributions, 3 refusals to attribute)". **L6.** The order of commits is given with times in the
  README. **L7.** This section. **L8.** Kappa values added. **L9.** Screenshots retaken. **L10.** "A page outside
  Calder's official web address". **L11.** The registry hash is computed from the value read once; the cover says when
  its log is full (`log_full`); the several-location-states case of the 2021 profile is documented. **L12.** ICD 203
  fine print added. **L13.** No migration path: stated in Limits. **L14.** Clipboard note: no action (nothing in the
  site writes to the clipboard). **L15.** Prior art added. **L16.** "Hand-written mutants" throughout. **L17.** The
  8 Dec click-through is recorded in examples/live-try-t3.json, rebuilt from the chain and verified.

**After the fixes** (contract `962b0413…`, amendment 3). 437 direct tests pass; 191 of 191 hand-written mutants are
caught (173 desk, 18 cover). Story s2: 18 transactions, all 3 to 0. Trap gallery (public version) e3: 35 of 36, one
wrong "declines" record (g35); held-out traps h3: 29 of 30 (h26 again); the 24 earlier real pages, live (l4, not held
out): 17 of 21. **Fresh held-out real statements** (the audit's "nice to have", collected after amendment 3, frozen and
labelled by two separate passes before reading, read once): 0 wrong records of 15; 7 of 12 expected records with the
right main answer against either labeller; 3 of 3 expected refusals; 5 missed. Details, with the governments named, in
eval/RESULTS-REAL.md. The labellers are AI passes of the same model family as the builder.

**Left as known limits** (stated in the README): word-based negation and tripwire rules; the boundary between
"declines" and "nothing yet" (h26, g35); unnamed incidents are refused unless the quote states their time (F09, F10);
a group named without a state (F11, F12) is not recorded; redirects and render-mode text (M5); desks deployed before
amendment 3 keep the old behaviour.

## 3. Final independent check (9 Dec 2026): "ready after small fixes"

A second auditor, new to the project, re-ran the tests and the full mutation check, recomputed the fresh held-out scores
and kappa from the raw files, read transactions and views on chain (including `check_preview` on the try contract),
added 14 mutants of their own, and reviewed the site. The report is kept outside this repository. Every finding and
what changed:

* **F1 (Medium). The negation backstop missed negation after the likelihood word ("very likely did not"), and the public
  text overclaimed.** Phase 1 narrowed the wording. Amendment 4 then widened the code: a negating word after the term in
  the same clause, denying words anywhere earlier in the clause ("rejects ... reports that"), comma parentheses, hedges
  ("cannot rule out", "may have"), denials ("not responsible", "no evidence") and German, French and Dutch negation are
  refused. Every example in the audit's table is now refused (tests/direct/test_amendment4.py). Re-checked offline, the
  new rules refuse none of the 178 readings recorded in earlier runs. The remaining limits (a plain negation more than
  five words back, wording outside the lists, other languages) are in Limits and DESIGN.
* **F2 (Medium). A same-day withdrawal read before the attribution lost for good.** Fixed in amendment 4: within a day,
  withdrawals apply last, so a withdrawal wins whichever is read first (test, and the auditor's mutant E).
* **F3 (Medium). A page read two ways: the reading recorded last won and the first could never return.** Fixed in
  amendment 4 with the fail-safe option: a day whose statements disagree on who is blamed is CONTESTED and no attribution
  is in force from it; the status lists `contested_dates`; the example cover is not paused by it under 2023 and treats it
  as silent under 2021. The result no longer depends on the order of reading, so refusing an identical re-read can never
  change a position. A wrong agreed reading can cancel a right one but cannot replace it (stated in Limits).
* **F4 (Medium, accuracy). "Never named".** Corrected in REVIEWS and PROGRESS: the earlier working id survives in frozen
  records under eval/ and in the Studio transactions.
* **F5, F13 (Low). Fresh-set framing.** "13 new official statements from 8 governments (2 of them, the UK and US, also
  in the first set)"; RESULTS-REAL corrected; the README says the builder wrote the incidents after seeing the pages.
* **F6 (Low). The H2 evidence on Studio was overstated.** Corrected; then a fictional page that withdraws the
  attribution and adds "the investigation continues" was read on the amendment 4 try contract: recorded as a
  withdrawal, 3 of 3 (examples/live-try-t5.json).
* **F7 (Low). The creator-text check was easy to get around.** DESIGN and REVIEWS softened; amendment 4 also refuses the
  answer's own field names and declarative rules ("count as", "pages naming", "retracts") and "=" in names. A paraphrase
  can still pass; the fence and the code checks are the defence.
* **F8 (Low). Cooldown wording.** DESIGN now says which variants share a cooldown and that duplicates are refused anyway.
* **F9 (Low). Tile wording.** "7 of 12 expected records (10 attributions, 2 refusals to attribute)"; the gallery tile
  says the pages were written by the builder; the re-read tile says how many times the pages were read before.
* **F10 (Low). Real names in tools/make_fresh.py.** Moved to eval/fresh/ (same bytes; FROZEN.json keeps the old path).
* **F11 (Low). Seven of the auditor's 14 mutants survived.** Tests added for each (same-day ordering, the cap exemption,
  later declines after a withdrawal, the five-word limit, the by-date view for other governments, combined negation, a
  repeat attribution on a later day); all 14 mutants are now in tools/mutate.py. One earlier test stopped telling
  "criminals" from "declines" because amendment 4 refuses its hedged sentence; it was rewritten.
* **F12 (Low). Kappa wording.** "over the 12 items both passes labelled as records".
* **F14 (Low). Clause naming.** "The Lloyd's Market Association's 2023 model clause", "the LMA's 2023 model clause,
  LMA5567A".
* **F15 (Low). Raw codes in try-it.** Every refusal code now has plain words; the CONTESTED status too.
* **F16 (Low). How the 2021 example treats a withdrawal.** Stated in DESIGN section 7.
* **F17 (Info). "Ostmark" in frozen records.** Noted in eval/fictional_world.py.

**After the fixes** (amendment 4, contract `f2a770c8…`). 493 direct tests pass; 223 of 223 hand-written mutants are
caught (204 desk, 19 cover), including all 14 of the auditor's. Story s3: every call agreed. Trap gallery (public
version) e4: 35 of 36 (g35 again, recorded as "declines"); held-out traps h4: 29 of 30 exactly as labelled, the 30th
with the right main answer, 0 wrong records (h26 refused). The audit's withdrawal case read live on the try contract:
recorded as a withdrawal. The fresh held-out run stays the amendment 3 result (0 wrong records, 7 of 12 expected records,
3 of 3 refusals); the offline re-check with amendment 4's rules leaves it unchanged.

**Still open** (stated in the README Limits): the word rules are lists, not a parser; "declines" versus "nothing yet"
(g35); unnamed incidents and groups named without a state are not recorded; redirects and render-mode text; a wrong
agreed reading can cancel a right one through CONTESTED; desks deployed before amendment 4 keep their old rules.


## 4. Portal steward review and two independent checks (16 Dec 2026)

The GenLayer portal steward rejected the 13 December submission with one case: an attribution, then two dated
statements that each explicitly withdraw it, with no attribution between. The first withdrawal gave WITHDRAWN; the
second turned the position into DECLINED although it only reaffirms the withdrawal. Fix: once withdrawn, a further
withdrawal keeps WITHDRAWN (the newest one is reported), and so does a later plain "we decline" (counted in
`later_declines_ignored`); only a new attribution replaces it. The steward's case is the first test in
`test_second_withdrawal_keeps_withdrawn`, with every reading order, `as_of` and `issued_by` cut.

Two independent checks by separate Artificial Intelligence Agents (not the one that wrote the fix) then searched every
short sequence of statements exhaustively, in every reading order, against stated invariants, and ran the desk and the
cover end to end. What they found and what changed:

| Finding | Change |
|---|---|
| A withdrawal after a contested day and a plain decline gave DECLINED (same class as the steward's case; in HEAD too) | a withdrawal gives WITHDRAWN whenever an attribution, contested or not, was made on or before its day |
| A later page that agrees but only *describes* the incident un-named it, so the cover went from PAUSED to NOT_PAUSED; with two same-day pages the result depended on reading order (in HEAD too) | the views' `match` is NAMED while any statement of the attribution in force names the incident |
| A page that repeats the attribution in force, beside a "we decline" of the same day, made the day CONTESTED and un-paused the cover (in HEAD too) | a day is CONTESTED only when its statements, each applied alone, would leave different positions; with nothing in force an attribution and a decline of one day stay contested |
| A same-day correction (an attribution that retracts an earlier one) was CONTESTED, while a same-day withdrawal wins (in HEAD too) | corrections apply after the other statements of their day and before withdrawals; two corrections that disagree are contested |
| `later_declines_ignored` counted days, not statements | counts statements |
| Not changed | a plain decline after a contested day gives DECLINED (pinned by `test_contested_day`, a design choice); on one day STATE vs STATE_DIRECTED for the same state is labelled by the page read last (same class, same cover decision) |

Results: 504 direct-mode tests (the checks' cases are tests in `test_engine.py`, `test_review_16dec.py` and
`test_review_16dec_e2e.py`); mutation check 239 of 239 caught (220 desk, 19 cover), 16 of them new for these rules.
Live check of the steward's case on Studio: `examples/live-try-t6.json`.


## 5. Portal steward review (17 Dec 2026) and a steward simulation (18 Dec 2026)

The steward rejected the 16 December resubmission with one case: on a statement blaming a state-directed group, a
validator reading STATE_DIRECTED accepted a leader's STATE (or the reverse), because the canonical reading compared the
verdict by class (amendment 1). The record could then say ATTRIBUTED_TO_STATE where the page blames a directed group.
Fix: every field the record stores is compared with the validator's own reading (the full verdict, the document type,
the parties a withdrawal names); the fields that are the leader's alone are listed by `get_rules`.

Before filing again, an independent "steward simulation" (a separate Artificial Intelligence Agent given every past
steward rejection and the portal rules, attacking the contract and the try page) found that the fix would itself be
rejected, and found more:

| Finding | Change |
|---|---|
| The full-verdict fix made a press release (STATE) and an advisory (STATE_DIRECTED) of the same day, about the same state, CONTESTED | same-day statements that blame one state, directly or through a group it directs, blame one party; the STATE_DIRECTED one is reported |
| A correction that negates the old party and names a new one in one sentence was refused on every node, so the old party stayed on record | recorded as UNSETTLED: its day is CONTESTED, nobody is named from it; a later attribution settles it |
| A withdrawal of the old party, after a new attribution, withdrew the new one | code took every state named in the withdrawal as withdrawn (replaced in section 6) |
| A final assessment that "will not attribute it to any state", after an attribution, left the attribution in force | a later plain decline while an attribution is in force makes that day CONTESTED |
| An updated page took the date of the first version | the prompt asks for the date of the update when the reading reports it |
| Leader-only fields were not listed; an oversized answer was accepted | `leader_only_fields` in `get_rules`; validators reject an answer over a size cap |
| Text struck through by CSS was read | dropped like `<del>` |
| Denials ("rejects claims that"), conditions ("if ... was responsible"), "does not, on the evidence available today, attribute ... to" and reported speech ("Ostmark's Foreign Office said that ...") were recorded | Q_HEDGED for a denying verb anywhere, a condition, or a negation followed within seven words by an attributing word and the named state; Q_SPEAKER when another registered government is named just before a reporting word |

The new code rules were re-checked offline on every reading recorded in the earlier Studio runs (178 readings, 12
records; `eval/records/recheck-steward-sim-18dec.json`): none would now be refused and no government's position changes.
A first version of the speaker and denial rules would have refused four earlier readings (a real Department of
Justice statement naming a "Korea Expo" front company after "alleges", and "presumed innocent" beside a criminal
attribution); both rules were narrowed and these shapes are tests.



## 6. Steward simulation 2 (18 Dec 2026)

A fresh reviewer, given the same material and the first simulation's fixes, found the fold sound (exhaustive over up
to three statements in every reading order, 30,000 longer random sequences) and rejected the rules that feed it. The
report and its scripts were kept with the project's review files.

| Finding | Change |
|---|---|
| A (High): a withdrawal took every state named in its sentence as withdrawn, so a co-signer ("Calder and Ostmark withdraw"), a place, a state ruled out, or "Foreign Office" inside "Federal Foreign Office" left the withdrawn attribution in force | readers report `withdrawn_party` and `withdrawn_date`, compared by validators; code keeps them only if the sentence bears them out (longer names of other entries masked), else drops them |
| B (High): a withdrawal of "its statement of 12 November" (or of an advisory naming only the group) withdrew a newer attribution to another state | a date binds the withdrawal to that day's parties; a withdrawal naming neither, after a change of party, is CONTESTED |
| C (Medium-High): the reported-speech rule refused withdrawals, corrections and joint statements | never applied to withdrawals or corrections; co-speakers and nouns ("partner states") are not reported speech |
| D (Medium-High): clear corrections became UNSETTLED ("not by the bureau itself but by a group working for it", "which denies any involvement", "evidence provided by", "no longer attributes ... and now attributes") | "not X but Y" asserts Y when Y is the party recorded; an accused's denial, "provided by" and "if necessary" do not hedge |
| E: a named withdrawal after a contested day withdrew both parties | only the named party is taken out; the other stays in force |
| F: the 2021 cover example called a contested state silent; a technical advisory's "does not attribute" disclaimer could read as a decline | `PENDING_CONTESTED` with its own words; the prompt makes such a disclaimer NO_ATTRIBUTION |
| G: an UNSETTLED record's reason was the leader's alone and not listed | listed in `leader_only_fields` |
| H: backstop gaps (nothing to suggest, too early, speculation, would attribute, words set off by commas, negated CRIMINAL attributions, more CSS strike forms) | refused or dropped |
| I: try page showed an UNSETTLED record as "criminals"; rules text was stale | fixed |

Tests: `tests/direct/test_steward_sim2_18dec.py` (every case above through the full contract with a validator, plus a
check that the status never depends on the order of statements recorded).
