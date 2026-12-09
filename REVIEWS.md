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
