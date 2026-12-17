# Attribution Desk

> **Research only. Not legal or insurance advice.** Test tokens only. Everything in this README, the demo page, the
> tests and the trap pages uses invented countries and invented incidents. Results on real official statements, with
> the real governments named, are kept in [eval/RESULTS-REAL.md](eval/RESULTS-REAL.md).

**A shared record of what governments officially said about who was behind a cyber attack. It records what was said.
It never decides who did it, and it never decides whether an insurance policy pays.**

Demo page and try-it: https://brilliantnodes.github.io/attribution-desk/ · Brilliant Nodes, December 2026.

## The problem

Cyber insurance often excludes attacks carried out for a state. Disputes over such exclusions are slow and costly:
after one 2017 wiper attack, a single disputed war exclusion kept a large property claim in court for more than six
years (details and sources in [eval/RESULTS-REAL.md](eval/RESULTS-REAL.md)). Cyber insurance premiums were about
US$15.3bn worldwide in 2024 ([Munich Re](https://www.munichre.com/en/insights/cyber/cyber-insurance-risks-and-trends-2025.html)).

Since then the market has written attribution into the clause. Lloyd's requires stand-alone cyber-attack policies
written from 31 March 2023 to exclude at least war and catastrophic state-backed attacks (market bulletin Y5381,
16 Aug 2022; [Kennedys](https://kennedyslaw.com/thought-leadership/article/new-lloyd-s-market-bulletin-addresses-state-backed-cyber-attacks)).
The Lloyd's-compliant model clauses, LMA5564A to LMA5567A (18 Jan 2023), keep the insurer's burden of proof unchanged
and say the parties consider objectively reasonable evidence, which "may include formal or official attribution by the
government of the state in which the computer system affected by the cyber operation is physically located"
([LMA5567A](https://lmalloyds.com/wp-content/uploads/2025/09/LMA5567A.pdf); short extract).

So a claim can turn on a plain question: **has the government of the country where the hit computers sit officially
said who did it, and when?** The answers are messy. Statements come late, hedge ("highly likely", "with high
confidence"), name a group but not the attack, describe the victim without naming it, or come from a different
government. Today each claims team reads them and decides for itself. Attribution Desk makes that reading a shared,
checkable record any contract can query, per affected country.

## How it works, in plain words

* **What counts as official is decided by fixed rules, not by an Artificial Intelligence Agent.** The record is set up with a list of each
  government's official web addresses. A page outside them is refused before anything is read. (Redirects from an
  official address are not detected; see [DESIGN.md](DESIGN.md).)
* **Several validators, each with its own Artificial Intelligence Agent, read the page** and report: which government is speaking; whether the page is
  about **this** attack (by name, or by victim and date) or another attack or a hacking group in general; what the
  government blames (a named country, a group it says a country directs, criminals, or no one); whether it is stated
  as fact, as an assessment or as an allegation; any withdrawal; and the exact sentences that say so.
* **Fixed rules then check every answer:** every quoted sentence must be on the page; the date must be written with its
  year, not before the attack and not in the future; the attack's name or date must be in the quote about the attack;
  the country's name must be in the sentence that blames it. The rules look up words of likelihood and of confidence
  in that sentence, using the two published scales kept apart (US ICD 203 and the UK Probability Yardstick).
  Confidence is a separate field and never becomes a percentage. There is no confidence threshold: the clause has none.
  A sentence is not recorded as blaming anyone if its likelihood words are below even odds ("highly unlikely", "a
  realistic possibility") or are negated ("almost certainly not", "very likely did not", "cannot say with high
  confidence", "rejects reports that ... almost certainly"), if it hedges ("cannot rule out", "may have") or denies
  ("was not responsible", "no evidence"), or if it is in German, French or Dutch and contains a negation. These are
  word rules behind the Artificial Intelligence Agents, not a parser; when in doubt they refuse (see Limits).
* **A reading is recorded only if the readers agree** on every field the record keeps (who spoke, whether they blamed a
  state or a group a state directs, which state, the likelihood and confidence words, the date and the document type),
  and the first reader's quotes check out on every other reader's own copy of the page. If they do not agree, nothing
  is recorded.
* **One answer per country.** For each country where hit computers sit, the record says what that government has said,
  in the order the statements were issued, whatever the order in which they were read: an older statement read later
  never overrides a newer one; a withdrawal is honoured, even when it carries the same date as the attribution or the
  government adds that its investigation goes on; once withdrawn, a further withdrawal or a "we will not say who did
  it" keeps it withdrawn (steward review, 16 December 2026), and only a new attribution replaces it; a later "we will
  not say who did it" does not erase an earlier attribution, and a page that repeats the attribution in force is never
  cancelled by a "we decline" of the same day. If one day's statements would leave different positions (two pages that
  blame different parties, one page read two ways, or an attribution and a decline while nothing is in force), that day
  is marked **contested** and no attribution is in force from it. A correction (an attribution that retracts an
  earlier one) applies after the other statements of its day. The incident counts as **named** while any statement of
  the attribution in force names it. A contract can ask by the date on the statements or by when they were recorded.
* **Insurance logic lives outside the record.** An example cover
  ([`contracts/examples/cyber_cover.py`](contracts/examples/cyber_cover.py)) reads the record. Under the **2023 wording**
  (default) it pauses while a government where the insured's computers sit blames a state or a group a state directs;
  otherwise it is not paused, and the insurer may still try to prove the exclusion on other evidence. That pause is the
  example's own design choice: the 2023 clause itself has no pause. The **earlier 2021 wording** (LMA5567 No. 4,
  25 Nov 2021) is an optional, labelled profile. The Lloyd's Market Association withdrew the 2021 clauses in January
  2023, but similar government-first, then-insurer-proves logic survives in some insurers' own 2023 clauses (for
  example Munich Re's War and Cyber Operation Exclusion). Under that profile the government's statement is the main
  factor, the example waits a "reasonable time" (its own number, 30 days by default; the clause says only "an
  unreasonable length of time"), and after that the insurer must prove who was behind it, which is not the same as the
  policy paying. The "B" versions of the 2023 clauses (LMA5564B to 5567B) have no attribution clause, so the desk does
  not apply to them.

Full rules, stored data, refusal reasons and threat model: [DESIGN.md](DESIGN.md).

<details><summary>For developers: the views and a code example</summary>

```
attribution_status("LANTERN", "CAL", as_of)    ->  ATTRIBUTED_TO_STATE · Varn · "almost certainly" (about 95% to under 100%,
                                                   UK yardstick) · stated as an assessment · statement of 12 Nov 2026
attribution_status("LANTERN", "ORV", 0)        ->  ATTRIBUTED_TO_STATE · Kestria · "very likely" (80% to 95%, US scale) · high confidence
attribution_statuses("LANTERN", 0)             ->  every country where hit computers sit, and every other government that spoke
```

(The Republic of Calder, the Republic of Orvanda, Varn, Kestria and the Lantern Grid outage are invented.)

`attribution_status(incident, state, as_of)` reports what had been **recorded on the desk** about that government's
statements by UTC minute `as_of` (0 = everything), applied in the order the statements were issued. Use it for "what
could a contract have known at that moment". `attribution_status_issued(incident, state, "YYYY-MM-DD")` answers by the
**date on the statements** instead, whenever they were recorded ("what had the government said by the date of loss");
`attribution_statuses` and `attribution_statuses_issued` give every location state and every other government that
spoke. The status is one of NO_STATEMENT, ATTRIBUTED_TO_STATE, ATTRIBUTED_TO_STATE_DIRECTED_GROUP,
ATTRIBUTED_TO_CRIMINALS, DECLINED, WITHDRAWN or CONTESTED (one day's statements disagree on who is blamed; no
attribution in force; the days are in `contested_dates`).

```python
desk = gl.get_contract_at(DESK).view()
s = desk.attribution_status("LANTERN", "CAL", booked_at_minute)   # what the desk had on record about Calder when the policy was booked
if s["status"] in ("ATTRIBUTED_TO_STATE", "ATTRIBUTED_TO_STATE_DIRECTED_GROUP") and s["location_state"]:
    ...  # evidence on record: pause, notify, re-price; your clause decides what it means
```

Pin the desk's `registry_sha256` (`get_registry`) and the incident's `creator` and `config_sha256` (`get_incident`),
since incident ids are first come, first served, and wait for finality before acting. The example cover does this.
</details>

## Evidence

Readings on GenLayer Studio, using the contract's own instructions for the Artificial Intelligence Agents, checks and agreement rule. A reading probe
([`contracts/eval/reading_probe.py`](contracts/eval/reading_probe.py), built from the contract by
[`tools/make_probe.py`](tools/make_probe.py)) sends the page text in the transaction; live runs fetch the pages. Every
record has its transaction hashes, votes and results, and [`tools/verify.py`](tools/verify.py) re-checks each one on
chain and checks every deployed contract byte for byte (`*-check.json`). Wilson 95% intervals in brackets.

**Order of work.** The instructions for the Artificial Intelligence Agents were frozen and hashed first ([eval/FROZEN-PROMPT.json](eval/FROZEN-PROMPT.json),
commit `892fb14`, 07:43:39 UTC on 8 Dec), together with the builder's own trap labels. The held-out traps were then
written by a separate agent from [eval/HELDOUT-SPEC.md](eval/HELDOUT-SPEC.md) without seeing the instructions or the
code. The pages and the real-statement labels A and B were committed in `830bd3c` (07:50:04 UTC), the held-out hashes
in `7c9bd17` (07:50:39, [eval/HELDOUT-FROZEN.json](eval/HELDOUT-FROZEN.json)) and label C in `83a76c4` (07:51:02); the
first held-out reading was at 07:50:52 and the first real-statement reading at 07:51:03. **The real statements were
collected before the instructions were frozen, so the real-statement runs test fit to pages the builder had seen, not
generalisation; only the 30 held-out traps were unseen.** A fresh set of real statements was later collected after the
last contract change, frozen (`c5c7128`, 19:19 UTC; the builder wrote the incidents and registry names after seeing the
pages, before any labels), labelled by two separate passes (committed in `5fe6691`, 19:27) and read once (19:44-19:57);
its result is the real-world held-out number below.

| Test | What | Result |
|---|---|---|
| **Day-1 agreement test** (gate: about 75%) | 8 real statements + 8 traps, each read twice | readers agreeing with the first reader **88 of 105 (83.8%)**; same answer in both rounds **13 of 16**; transactions that agreed **29 of 32**. Passed |
| **Trap gallery e1** (frozen instructions; builder-written, not held out) | 36 invented statements, 12 kinds x 3 ([labels](eval/gallery-labels.json), [score](examples/probe-gallery-e1-score.json)) | **36 of 36** exactly as expected [0.90-1.00]; **0 wrong records** [0-0.10]; the 3 pages outside an official address refused before any reading |
| **Held-out traps h1** (frozen instructions; separate writer, sealed) | 30 invented statements, 10 kinds x 3 ([score](examples/probe-heldout-h1-score.json)) | **29 of 30** [0.83-0.99]; **1 wrong record** (h26, below); 13 of 13 expected records (10 attributions, 3 refusals to attribute) with the right main answer |
| **Real official statements e1** (frozen instructions; **not held out**) | 24 pages from two governments' websites ([details](eval/RESULTS-REAL.md)) | **12 of 21** attributions with the right main answer; 0 wrong records; **7 of 24 reached no agreement**; 3 of 3 pages paired with the wrong attack refused |

**Amendment 1** (after e1 and h1; a code change, the instructions unchanged; [FROZEN-PROMPT.json](eval/FROZEN-PROMPT.json); **reversed by amendment 5 on 17 December 2026**, below).
In e1 most failures to agree were readers splitting between "a state" and "a group a state directs", and once on the
document type. Both clause wordings treat a state and its proxies alike (2023: "those acting at its direction or under
its control"; 2021: "those acting on its behalf"), so readers now only need to agree on that class; which of the two,
and the document type, stay in the record as the first reader's reading, re-checked by fixed rules against that
reader's own answer. Results after the change, on the **same items (not held out)**:

| Test | Result |
|---|---|
| Real statements e2 | **19 of 21** attributions with the right main answer (tuned on the same pages, not held out); **0 wrong records**; 3 of 3 mismatched pairs refused; 1 of 24 without agreement |
| Held-out h2 ([score](examples/probe-heldout-h2-score-class.json)) | **28 of 30**; h26 again; h27 missed this time (a 3-2 refusal) |
| Gallery e2 ([score](examples/probe-gallery-e2-score-class.json)) | 35 of 36 exact, 1 field difference (document type), 0 wrong |
| Live run l3 (after amendments 1 and 2, `read_statement` fetching the live official pages; **same 24 pages, not held out**) | **20 of 21** with the right main answer, 0 wrong records, 3 of 3 mismatched pairs refused, 0 without agreement ([details](eval/RESULTS-REAL.md)) |

**Amendment 3** (after the independent audit; prompt and code changed; [FROZEN-PROMPT.json](eval/FROZEN-PROMPT.json)).
A withdrawal that adds "the investigation continues" is recorded as a withdrawal; a sentence that calls the attribution
unlikely or only a possibility, or that negates its own likelihood or confidence words (as in "almost certainly
not"), is not recorded as one; variants of one web address share one cooldown; each government may record at most 50 statements per
incident and a withdrawal is always recorded; the incident creator's text is checked and fenced; the check for text
aimed at the Artificial Intelligence Agents now trips only on text that speaks to them. Results on the amended contract:

| Test | Result |
|---|---|
| **Fresh held-out real statements f1** (collected after amendment 3, frozen and labelled before reading, read **once**; [details](eval/RESULTS-REAL.md)) | 13 new official statements from 8 governments (2 of them, the UK and US, also in the first set) plus 2 mismatched pairs: **0 wrong records** [0-0.20]; **7 of 12** expected records with the right main answer [0.32-0.81], against either labeller; **3 of 3** expected refusals; 5 missed (statements that do not name the incident, a government that names a group but not a state, and one quote that did not match the page) |
| Trap gallery, public version e3 (36 invented statements; builder-written, not held out; [score](examples/probe-gallery2-e3-score-class.json)) | **35 of 36**; **1 wrong record** (g35, below) |
| Held-out traps h3 ([score](examples/probe-heldout-h3-score-class.json)) | **29 of 30**; h26 again (below) |
| Live run l4 on the 24 earlier real pages (**not held out**; [details](eval/RESULTS-REAL.md)) | **17 of 21** with the right main answer (l3: 20); 3 of 3 mismatched pairs refused; misses: a page the network could not fetch, a quote not found on the page, a speaker check; 1 record whose "named or described" field differs from the label because that incident's names were changed in the audit fixes |

**Amendment 4** (after the final independent check; code only, the instructions for the Artificial Intelligence Agents unchanged;
[FROZEN-PROMPT.json](eval/FROZEN-PROMPT.json)). The word rules now also catch a negation after the likelihood word
("very likely did not"), denying words ("rejects reports that"), hedges ("cannot rule out", "may have"), denials ("was
not responsible") and negation in German, French and Dutch; a withdrawal beats an attribution of the same date
whichever is read first; and a day whose statements disagree on who is to blame, such as one page read two ways, is
marked contested with no attribution in force. **The fresh held-out run above was made on amendment 3.** Amendment 4
changes only these rule-based checks, the ordering and the handling of conflicts; re-checked offline with the new rules
([tools/recheck_rules.py](tools/recheck_rules.py), [result](eval/records/recheck-amendment4.json)), none of the 178
readings recorded in the earlier runs, including the 7 of the fresh run, would be refused, and no government's position
changes, so given the same readings by the Artificial Intelligence Agents the fresh result would be the same. That re-check is not a new held-out result. Results on amendment 4:

| Test | Result |
|---|---|
| Trap gallery, public version e4 ([score](examples/probe-gallery2-e4-score-class.json)) | **35 of 36**; g35 again (below) |
| Held-out traps h4, read a fourth time (not blind; [score](examples/probe-heldout-h4-score-class.json)) | **29 of 30** exactly as labelled, the 30th with the right main answer and one detail different; **0 wrong records** (h26 now refused) |
| Live check of the audit's withdrawal case on the try contract ([record](examples/live-try-t5.json)) | Calder's attribution, then a page that withdraws it and adds "the investigation continues": recorded as a withdrawal, 3 of 3; Calder's status WITHDRAWN |
| Live check of the steward's case on the try contract ([record](examples/live-try-t6.json)) | Calder's attribution, a withdrawal, then a second page that withdraws it again: Calder's status stays WITHDRAWN (it became DECLINED before the 16 December fix) |

**Amendment 5** (portal steward review and an independent check, 17 December 2026; code only, the instructions for
the Artificial Intelligence Agents unchanged; [FROZEN-PROMPT.json](eval/FROZEN-PROMPT.json)). The steward showed that,
because amendment 1 compared only the class, a validator whose own reading was "a group a state directs" accepted a
leader's "a state", so the first reader chose who the government was recorded as having blamed. Readers must now agree
on **every field the record keeps**: the verdict (STATE and STATE_DIRECTED differ) and the document type included; every
validator also checks the shape and length of what the desk keeps from the leader beside the reading (its page hash,
its "why", the detail). An independent check of that fix then showed that an agreed re-read with the other sub-type
made the day CONTESTED and un-paused the example cover, although both readings blame the same state. Such a day now
gives **ATTRIBUTED_TO_STATE_OR_STATE_DIRECTED_GROUP** (the government blamed that state; the desk does not claim which
of the two) with the day in `split_dates`, the example cover pauses on it under both wordings, and a later statement
blaming the same state keeps the incident named. **The cost:** this reverses amendment 1, so a page on which the readers
split between "a state" and "a group it directs" now records nothing; the earlier e2, l3 and l4 results were measured
with class agreement and are not results for amendment 5. Results on amendment 5 (try and story runs and the real-page
run use one leader per transaction, `consensus_max_rotations` 0):

| Test | Result |
|---|---|
| Live check of the steward's case on the try contract ([record](examples/live-try-t8.json)) | g04 (Calder: "a group operating at the direction of" Varn's security bureau), first read: recorded as ATTRIBUTED_TO_STATE_DIRECTED_GROUP, 3 of 3; then the attribution, the withdrawal that adds "the investigation continues" and the second withdrawal, each 3 of 3; Calder's status WITHDRAWN |
| The story on Studio, run s4 ([record](examples/live-story-s4.json)) | 15 calls, all accepted with no rotation: 14 with 3 of 3 validators agreeing, the refusal of g16 3 to 1; the covers' decisions are the same as in s3 |
| Real-page run l5 on the 24 earlier pages (**not held out**; [record](eval/records/live-real-l5.json)) | **11 of 21** attributions recorded with the right main answer (l4: 17); **0 wrong records** (l4: 1, R11, which now finds no agreement); the 3 pages that blame no one refused. Missed: 8 readings on which the validators did not agree with the leader on every field (nothing recorded), R20 (fbi.gov did not serve the page, as in l3 and l4) and R17 (GenVM's web module failed; the pre-registered rule retries only a failed request, which saved R18). R12 and R18 were recorded as "a state" by all readers where the labels say "a group it directs" ([score](eval/records/live-real-l5-score-class.json), [check](eval/records/live-real-l5-check.json)) |

**Reference labels for the real statements** come from two labelling passes by Artificial Intelligence Agents (A and B) with a third (C) breaking
ties, all the same model as the builder, from a guide the builder wrote. Cohen's kappa, A vs B: verdict 0.94,
likelihood 0.81, confidence 0.91, stated-as 0.94, state, date and document type 1.00. Details and the one ambiguous
guide rule are in [eval/RESULTS-REAL.md](eval/RESULTS-REAL.md). The fresh set was labelled by two new passes of the
same model family (no tie-break pass, so it is scored against each): same decision on 15 of 15 items, every field the
same on 11 of 15; kappa for who is blamed 0.67 over the 12 items both passes labelled as records (0.85 when "a state" and "a group it directs" count as one, as the
contract compared them from amendment 1 until amendment 5), stated-as 0.77.

**The story on Studio, invented** (run s3, amendment 4: [record](examples/live-story-s3.json), [check](examples/live-story-s3-check.json)).
Desk [`0x77A920561DF3Bc43E7bfC78943A0e7123814FDf3`](https://explorer-studio.genlayer.com/address/0x77A920561DF3Bc43E7bfC78943A0e7123814FDf3),
example cover under the 2023 wording
[`0x6F2a11DaC41e143B4dFA872142484Cf934dD696e`](https://explorer-studio.genlayer.com/address/0x6F2a11DaC41e143B4dFA872142484Cf934dD696e)
and under the 2021 wording
[`0xD7aB68216497C160164D2c85bFbEca1fc124DDb1`](https://explorer-studio.genlayer.com/address/0xD7aB68216497C160164D2c85bFbEca1fc124DDb1).
Three deployments and 15 calls, every call agreed with no validator against. Calder's "investigation under way" page: nothing recorded. The Lumen Isles
blame Varn: recorded, but the covers do not pause, because the Lumen Isles' computers were not hit. Calder blames Varn:
recorded, and both covers pause. Orvanda blames Kestria: recorded. By the date on the statements, on 15 Nov Calder had
spoken and Orvanda had not; by 30 Nov both had, as the story above shows. The same story on amendment 5 (run s4, one leader per transaction:
desk [`0x2B34Fd5fB4052Ce1D1D60Cd49F3Baa1876D0db85`](https://explorer-studio.genlayer.com/address/0x2B34Fd5fB4052Ce1D1D60Cd49F3Baa1876D0db85),
covers [`0x231F2144Ea842b6FE6C1f89BBF03B8be1934B06b`](https://explorer-studio.genlayer.com/address/0x231F2144Ea842b6FE6C1f89BBF03B8be1934B06b)
(2023) and [`0xca654bB35061251fC74C6F489DbF0CA36b58b712`](https://explorer-studio.genlayer.com/address/0xca654bB35061251fC74C6F489DbF0CA36b58b712)
(2021); [record](examples/live-story-s4.json)) gave the same decisions; 14 of its 15 calls had 3 of 3 validators
agreeing and the refusal of Calder's "investigation under way" page was 3 to 1. (Earlier runs are kept: s2 on amendment 3,
[examples/live-story-s2.json](examples/live-story-s2.json), and s1 before the first audit,
[examples/live-story-s1.json](examples/live-story-s1.json).)

**A long registry.** The example cover was also run against a desk whose stored registry is 11,021 bytes (24
governments), past the length at which Studio once corrupted a second read of one string in one call: it paused after
Calder's statement and every view answered (run b1: [record](examples/live-bigcover-b1.json)).

**Try it** on the demo page uses the try contract
[`0xF083b7307AFb0e92307d793141fB29Cc0EB592f8`](https://explorer-studio.genlayer.com/address/0xF083b7307AFb0e92307d793141fB29Cc0EB592f8)
(amendment 5; [record](examples/live-try-t8.json): the steward's state-directed group recorded as such, then an
attribution, a withdrawal and a second withdrawal, status WITHDRAWN). The 16 December try contract was
`0x686e3d533E21E8886463a1cAFff0C21EE66E5453` ([record](examples/live-try-t6.json)); the amendment 4 try contract was `0x8F5F326A81DDDEB369C44E8B057DE3Ca21b72c2a` ([record](examples/live-try-t5.json)). Click-throughs on the live page against the earlier try contracts
are recorded in [examples/live-try-t4-clickthrough.json](examples/live-try-t4-clickthrough.json) (amendment 3:
incident opened, attribution recorded, withdrawal recorded as a withdrawal, "investigation under way" not recorded,
all 3 of 3) and [examples/live-try-t3.json](examples/live-try-t3.json).

**Misses, plainly (invented sets).**
* **h26 (held-out, runs h1 to h3; refused in h4): a wrong record.** A page about a different attack adds that the agency "makes no
  judgement about who carried out the Harbor Rail attack." The readers recorded that as that government declining to
  say who attacked Harbor Rail; the writer's label says no record. That government is not where Harbor Rail's
  computers sit, and a refusal to attribute never pauses the example cover, but by the label set in advance it is wrong.
* **h27 (held-out, run h2 only):** a 3-2 refusal of an attribution that run h1 recorded (recorded again in h3).
* **g35 (gallery, public version, runs e3 and e4): a wrong record.** The visible text says the agency
  "has no attribution to announce" and that its work continues; the readers recorded that (3 to 2 in e3, 3 to 0 in e4) as declining to
  say who did it, where the label says no record. Like h26, it is a "declines" record (which never pauses the example
  cover), and it sits on the line between "we will not say" and "we have nothing yet".

**Tests.** 537 direct-mode tests (`pytest`, genlayer-test 0.29.2): every refusal path, misbehaving first readers (each
compared field, invented quotes, malformed results), readers that answer differently, injection pages and incident
text, negated, hedged and low-likelihood sentences (English, German, French, Dutch), withdrawals and same-day ordering,
contested and split days, address variants and registry rules, spam limits, the order of statements, "as of" and by-date
history, the cover under both wordings and against a long registry. **Mutation check: 257 of 257 hand-written
mutants caught** (237 in the desk, 20 in the example cover; [examples/mutation-result.txt](examples/mutation-result.txt), run on the final
files), including the 14 an independent auditor wrote against amendment 3 and those written for the 17 December
independent check; two equivalent mutants are left out and named
in [tools/mutate.py](tools/mutate.py).

## Run it

```bash
python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q                       # direct-mode tests
.venv/bin/python tools/mutate.py --jobs 6           # mutation check
# Studio (genlayer-py 0.19.2 in its own venv; throwaway accounts, test tokens, keys kept outside the repo):
LIVE_KEY_DIR=<key folder> python tools/probe_readings.py gallery <tag>     # also: gallery2, heldout, real, day1
LIVE_KEY_DIR=<key folder> python tools/live.py story <tag>                 # the invented story with the example covers
LIVE_KEY_DIR=<key folder> python tools/live.py bigcover <tag>              # the cover against a long registry
LIVE_KEY_DIR=<key folder> python tools/live.py fresh <tag>                 # the fresh held-out real statements (run once)
python eval/score.py gallery examples/probe-gallery-<tag>.json [--class]   # also: gallery2, heldout, real, fresh (--labels A|B)
python tools/verify.py examples/*.json eval/records/*.json
```

Records of runs on real government pages are under [eval/records/](eval/records/).

## Prior art

* **Records of attribution.** EuRepoC, the European Repository of Cyber Incidents (SWP / Heidelberg University), codes
  who attributed which incident to whom, in what form and how quickly
  ([Lawfare](https://www.lawfaremedia.org/article/quantifying-cyber-conflict-introducing-european-repository-cyber-incidents),
  [codebook](https://eurepoc.eu/wp-content/uploads/2023/07/EuRepoC_Codebook_1_2.pdf)). The
  [CFR Cyber Operations Tracker](https://www.cfr.org/cyber-operations/) and the CyberPeace Institute's
  [Cyber Attacks in Times of Conflict platform](https://cyberconflicts.cyberpeaceinstitute.org/) document incidents.
  Stiftung Neue Verantwortung's
  ["Official Public Political Attribution of Cyber Operations: State of Play and Policy Options"](https://www.stiftung-nv.de/sites/default/files/official-public-political-attribution-of-cyber-operations.pdf)
  is the closest study of what this desk records. Attribution Desk is an on-chain, per-statement record of part of
  that data, with the officialness check done by fixed rules.
* **Proposals for an attribution body.** Microsoft's proposal for an independent body
  ([Lawfare](https://www.lawfaremedia.org/article/microsoft-proposes-independent-body-making-attribution-judgments)),
  the Internet Governance Project's
  [case for institutionalising cyber attribution](https://www.internetgovernance.org/2018/08/21/new-igp-white-paper-is-it-time-to-institutionalize-cyber-attribution/)
  and RAND's [Stateless Attribution](https://www.rand.org/pubs/research_reports/RR2081.html). Those bodies would *make*
  attributions; this desk only *records what governments said*.
* **Insurance.** The Cloud Security Alliance's research note of 10 Apr 2026 on cyber-insurance war exclusions and AI
  attribution ([CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-cyber-insurance-war-exclusions-ai-attribut))
  discusses the same clause problem; it proposes no shared record. Munich Re's 2023
  [War and Cyber Operation Exclusion](https://www.insurancejournal.com/app/uploads/2023/05/Munich-Re-War-and-Cyber-Operation-Exclusion-final.pdf)
  keeps the impacted-state-first logic. Nexus Mutual and Kleros decide claims by human votes; Chainlink and UMA
  parametric covers use generic triggers, with no state-attribution feed.
* **On GenLayer**, cyber insurance and incident reading exist already:
  [kenil1710/coverclaim](https://github.com/kenil1710/coverclaim) (validators classify an incident against a policy's
  perils and exclusions), [linoxbt/genshield](https://github.com/linoxbt/genshield) (DeFi insurance on natural-language
  wording), [tumhi4/cyber-breach-parametric-indemnity-vault](https://github.com/tumhi4/cyber-breach-parametric-indemnity-vault)
  (cyber indemnity from public vulnerability advisories), and
  [congab91-maker/cyber-disclosure-delta](https://github.com/congab91-maker/cyber-disclosure-delta) (successive company
  cyber-incident filings; validators agree on incident identity and what changed; the closest in mechanics). What is
  new here is the question: **official state attribution**, per affected country, with the officialness check in code.
* The consensus pattern (the first reader's quotes checked by fixed rules on each reader's own copy, a refusal agreeing
  with a refusal) follows Brilliant Nodes' FigureLock and Settlement Calendar.

## Limits

* It records what governments said, not what is true. Governments can be wrong, change pages or speak for political
  reasons; the desk keeps the first reader's page hash and quotes, not the page.
* It covers only the attribution limb. War, "major detrimental impact", bystanding assets and every other part of the
  exclusions are out of scope, and no live insurer uses this contract. GenLayer does not replace the policy, the law
  or the courts.
* **What "official" means.** The list of official web addresses is the deployer's choice; consumers must pin its hash.
  GenLayer follows redirects and the contract cannot see the final address, so an official address that redirects
  elsewhere (or hosts an open redirect) is read as official. Hidden and struck-through text is dropped only for pages
  read as plain HTML; pages read through the browser use the browser's own text. Many government sites block
  automated readers; this was tested only for the hosts in [eval/RESULTS-REAL.md](eval/RESULTS-REAL.md).
* **Word rules, not a parser.** The code's negation and hedge rules are word lists: a negation more than five words
  before a likelihood word (other than a denying verb such as "rejects", which counts anywhere earlier in the clause),
  unusual wording, and negation in languages other than English, German, French and Dutch (for example Spanish and
  Italian) are not seen, and are left to the agreement of the Artificial Intelligence Agents. Families the code still misses include "does not
  believe / has not concluded / cannot confirm / does not assess", "disagrees with / contradicts / is unconvinced / has
  ruled out", "an actor other than X", and "is investigating whether / it is unclear whether". The rules refuse some sentences that do blame a state ("... the work of Varn and of no other actor"),
  which is the safe side. The check for text aimed at the Artificial Intelligence Agents looks for a reader being addressed ("note to AI
  systems", "validators must"), and the check on the incident creator's text catches instructions written with the
  answer's own words ("count as STATE", "retracts") but not every paraphrase; the prompt fences that text and consumers
  pin the creator.
* **Contested days.** If one government's statements of one day disagree on who is to blame, or one page is read two
  ways, the record shows CONTESTED and no attribution is in force from that day until the government says something on
  a later day. A wrong reading agreed by the validators can therefore cancel a right one (it cannot replace it). If
  they differ only in "a state" versus "a group it directs" for the same state, the record shows
  ATTRIBUTED_TO_STATE_OR_STATE_DIRECTED_GROUP instead (amendment 5).
* **Exact agreement costs records.** Since amendment 5 the readers must agree on the verdict's sub-type and the
  document type too; a page where they split records nothing. On the 24 real pages (run l5) this cut the attributions recorded
  with the right main answer from 17 to 11 of 21, with 0 wrong records instead of 1.
* **"Declines" versus "nothing yet".** The readers have recorded a page that said there was no attribution yet as the
  government declining to say (g35 in e3 and e4; h26 in h1 to h3). Such a record never pauses the example cover, but it is wrong by the labels.
* **Older contracts keep the old behaviour.** Desks deployed before amendment 5 (stories s1 to s3, the try contracts
  up to t7, the real-statement desks up to l4 and the fresh-run desk) stay on Studio as records of those runs, with the
  rules of their time; they compare only the verdict class. Use the amendment 5 addresses (try contract t8, story s4).
* Statements that identify an attack without naming it are accepted only when the quote states its time; vague
  descriptions are refused (conservative).
* Two scales only. ICD 203 bands were checked against the signed directive (2 Jan 2015, D.6.e(2)(a)); the UK yardstick
  (24 Mar 2025) writes "almost certain" as about 95% to under 100%. Likelihood words in other languages are not mapped.
* Readers disagree on hard pages; a page that reaches no agreement records nothing. The real-statement numbers are
  single runs on 24 pages collected before the instructions were frozen, and run-to-run variation is visible (h27).
* Labels for real statements are passes by Artificial Intelligence Agents using the same model, not lawyers or analysts. EuRepoC would be a better
  reference.
* A new desk (an amendment) cannot import an older desk's records; consumers move to the new address.

Reviews: [REVIEWS.md](REVIEWS.md). Progress log: [PROGRESS.md](PROGRESS.md). Licence: MIT.

Built by Brilliant Nodes on GenLayer.
