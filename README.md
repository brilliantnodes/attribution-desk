# Attribution Desk

> **Research only. Not legal or insurance advice.** Test GEN only. The demo, the tests and the trap gallery use
> fictional countries and fictional incidents. Real governments appear only in the evaluation tables and data files
> below, described in neutral reported speech.

**A shared record of what governments officially said about who was behind a cyber attack. It records what was said.
It never decides who did it, and it never decides insurance cover.**

```
attribution_status("LANTERN", "CAL", as_of)      ->  ATTRIBUTED_TO_STATE · Varn · "almost certainly" (95-100%, UK-style yardstick)
                                                     · stated as an assessment · statement of 12 Nov 2026
attribution_status("LANTERN", "OST", 0)          ->  ATTRIBUTED_TO_STATE · Kestria · "very likely" (80-95%, US-style scale) · high confidence
attribution_statuses("LANTERN", 0)               ->  every state where affected computers sit, and every other government that spoke
```

(The Republic of Calder, Ostmark, Varn, Kestria and the Lantern Grid outage are invented.)

Demo page and try-it: https://brilliantnodes.github.io/attribution-desk/ · Brilliant Nodes, December 2026.

## The problem

In June 2017 the NotPetya malware disabled computers around the world. The drug maker Merck claimed about US$1.4bn
under its property insurance; its insurers relied on a war or hostile-acts exclusion, and the dispute ran in the New
Jersey courts until it settled in January 2024 on confidential terms
([Insurance Business](https://www.insurancebusinessmag.com/reinsurance/news/breaking-news/merck-settles-us1-4-billion-cyber-case-against-insurers-471917.aspx),
[Insurance Journal](https://www.insurancejournal.com/news/national/2024/01/05/754582.htm)). Cyber insurance premiums
were about US$15.3bn worldwide in 2024 ([Munich Re](https://www.munichre.com/en/insights/cyber/cyber-insurance-risks-and-trends-2025.html)).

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
checkable record any contract can query, per affected country and "as of" any moment.

## How it works

* **Who counts as official is code, not a model.** The desk is deployed with a registry: each government's official
  web sources (exact host and path prefix). A URL outside them is refused before anything is read.
* **`read_statement(incident_id, url)`** is the only non-deterministic method. The leader and every validator fetch
  the page themselves and their own model reports: which government speaks; whether the page is about **this**
  incident (named, or described by victim and date) or another incident or a campaign in general; what it attributes
  (a named state, a group it says a state directs, criminals, or a refusal to attribute); fact, assessment or
  allegation; any withdrawal; and the sentences that say so, copied exactly.
* **Code then checks everything it can:** every quote on the page; the URL's government among the speakers; the
  date written with its year, not before the incident, not in the future; the incident's name, or its time, in the
  incident quote; the attributed state's name in the attribution sentence. It finds the **likelihood words and the
  confidence words in that sentence itself**, by fixed tables for two published scales kept apart (US ICD 203 and the
  UK Probability Yardstick). Confidence is a separate field and never becomes a percentage. There is no confidence
  threshold: the clause has none.
* **Agreement.** A validator accepts a record only if its own reading is identical on the compared fields and the
  leader's own answer, re-checked by code on the validator's copy, gives exactly the leader's record. Any refusal agrees
  with any refusal.
* **Per state, as of any moment.** `attribution_status(incident, state, as_of)` reports what that government had said
  by then, in the order statements were issued: an older statement read later never overrides a newer one; a
  withdrawal is honoured; a later "we will not attribute" does not erase an attribution.
* **Clause logic lives in the consumer.** [`contracts/examples/cyber_cover.py`](contracts/examples/cyber_cover.py) is an
  example parametric cover that calls the desk across contracts. Under the **2023 wording** (default) it pauses while a
  government where the insured's computers sit attributes the incident to a state or a group a state directs. The
  **earlier 2021 wording** (LMA5567 No. 4, 25 Nov 2021) is offered only as an optional, labelled profile: the
  attribution is the "primary factor", a pending period runs for a set number of days, then the insurer must prove it.
  No money moves.

Full rules, state, refusal codes and threat model: [DESIGN.md](DESIGN.md).

## Use it from your contract

```python
desk = gl.get_contract_at(DESK).view()
s = desk.attribution_status("LANTERN", "CAL", booked_at_minute)   # what Calder had said when the policy was booked
if s["status"] in ("ATTRIBUTED_TO_STATE", "ATTRIBUTED_TO_STATE_DIRECTED_GROUP") and s["location_state"]:
    ...  # evidence on record: pause, notify, re-price; your clause decides what it means
```

Pin the desk's `registry_sha256` (`get_registry`) and the incident's `creator` and `config_sha256` (`get_incident`),
since incident ids are first come, first served, and wait for finality before acting. The example cover does this.

## Evidence

<!-- RESULTS:BEGIN -->
Readings on GenLayer Studio, through the contract's own prompt, code checks and agreement rule (the reading probe,
[`contracts/eval/reading_probe.py`](contracts/eval/reading_probe.py), built from the contract by
[`tools/make_probe.py`](tools/make_probe.py), sends the page text in the transaction), and end to end with
`read_statement` fetching live government pages. Every record has its transaction hashes, votes and decoded results;
[`tools/verify.py`](tools/verify.py) re-checks each one on chain and checks every deployed contract byte for byte
(`examples/*-check.json`). Wilson 95% intervals in brackets.

**Order of work, so the evidence is not circular.** The AI instructions (prompt) were frozen and hashed first
([eval/FROZEN-PROMPT.json](eval/FROZEN-PROMPT.json), commit `892fb14`), together with the builder's own trap labels.
The held-out traps were then written by a separate agent from [eval/HELDOUT-SPEC.md](eval/HELDOUT-SPEC.md) without
seeing the prompt or the code, and committed unopened with their hashes ([eval/HELDOUT-FROZEN.json](eval/HELDOUT-FROZEN.json))
before the first held-out reading. Real-statement reference labels come from two independent AI labelling passes run
by the main session from [eval/LABELLING-GUIDE.md](eval/LABELLING-GUIDE.md), with a third pass breaking ties
(EuRepoC, the human-coded repository, could not be fetched from this workspace and its licence was not confirmed).

| Test | What | Result |
|---|---|---|
| **Day-1 agreement test** (gate: about 75%) | 8 real statements + 8 traps, each read twice ([record](examples/probe-day1-d1.json), [report](examples/probe-day1-d1-report.json)) | validators agreeing with the leader **88 of 105 (83.8%)**; same reading in both rounds **13 of 16** (traps 8 of 8, real 5 of 8); transactions that agreed **29 of 32**. Passed, so "is it about this incident?" stays in the agreement |
| **Trap gallery e1** (frozen prompt; builder-written, not held out) | 36 fictional statements, 12 types x 3 ([labels](eval/gallery-labels.json), [score](examples/probe-gallery-e1-score.json)) | **36 of 36** exactly as expected [0.90-1.00]; **0 wrong records** [0-0.10]; the 3 lookalike sites refused by code before any reading |
| **Held-out traps h1** (frozen prompt; separate writer) | 30 fictional statements, 10 types x 3 ([score](examples/probe-heldout-h1-score.json)) | **29 of 30** [0.83-0.99]; **1 wrong record** (h26, below); 13 of 13 attributions recorded with the right core reading |
| **Real statements e1** (frozen prompt) | 24 official statements, text exactly as Studio fetched it ([set](eval/real-set.json), [score](examples/probe-real-e1-score.json)) | **11 of 24** exact; 12 of 21 attributions recorded with the right core reading; **0 wrong** by verdict class (2 recorded "a state" where the labels say "a group a state directs"); **7 of 24 reached no agreement** |

**Amendment 1** (after e1 and h1; a code change, the prompt text unchanged; [FROZEN-PROMPT.json](eval/FROZEN-PROMPT.json)
amendment 1). In e1 most failures to agree were validators splitting between "a state" and "a group a state directs"
(the UK WannaCry statement: "North Korean actors known as the Lazarus Group"), and once on document type. Both clause
wordings treat "a state, or those acting at its direction or under its control" alike, so validators now agree on the
class; which of the two, and the document type, stay in the record as the leader's reading, re-checked by code
against the leader's own answer but not compared with other validators' readings. Results after the change, on the
same items (so **not held out**):

| Test | Result |
|---|---|
| Real statements e2 ([score](examples/probe-real-e2-score-class.json)) | **19 of 21** attributions recorded with the right core reading; **0 wrong records**; 3 of 3 mismatched pairs refused; 1 of 24 without agreement |
| Held-out h2 ([score](examples/probe-heldout-h2-score-class.json)) | **28 of 30**; h26 again; h27 missed this time (a 3-2 refusal) |
| Gallery e2 ([score](examples/probe-gallery-e2-score-class.json)) | 35 of 36 exact, 1 field difference (document type, now a leader-only field), 0 wrong |

**End to end on the live government sites.** `read_statement` on the real contract, fetching gov.uk (plain GET),
justice.gov and fbi.gov (browser render), the White House archives and cisa.gov (GET) from Studio, with the URL checked
against each government's official prefixes: run **l3**, on the final contract, one desk
([record](examples/live-real-l3.json), [score](examples/live-real-l3-score-class.json), [check](examples/live-real-l3-check.json)):
**20 of 21 attributions recorded with the right core reading, 0 wrong records, 3 of 3 mismatched pairs refused, 0
without agreement**; the one miss is the FBI Colonial Pipeline page, which fbi.gov did not serve to Studio's browser
that time (F_FETCH). Nine records differ from the labels only in secondary fields (mostly the state vs state-directed
sub-type, which is the leader's reading after amendment 1, and stated-as on Justice Department releases). The views at
the end of the run give the per-country record for all 14 incidents (`views` in the record). Two earlier live runs are
kept: **l1** (begun on the contract before amendment 1) and **l2**. In both, two Justice Department pages read at the
same minute crashed GenVM's web module ("SENDING_REQUEST", state rolled back) and the next transaction on that desk
stayed pending, so the runner moved to a fresh desk and retried once (R11's release crashed the browser fetch again in
l2; plain GET works for that page, but the registry fixes one fetch mode per source). The final views of l1 and l2
failed for a reason found here: on Studio, a second read of the long registry string in one call returned corrupted
text (a control character at offset 4352), so `attribution_status` failed whenever the registry was over about 4 KB.
The contract now reads it once per call (amendment 2, view code only; readings unchanged), and l3's views work.

**The story on Studio, fictional** (run s1, final contract: [record](examples/live-story-s1.json),
[check](examples/live-story-s1-check.json)). Desk
[`0x9b9fC000d8c5DDF92E0C57985a9cb5927f3c78c2`](https://explorer-studio.genlayer.com/address/0x9b9fC000d8c5DDF92E0C57985a9cb5927f3c78c2),
example cover under the 2023 wording
[`0xdde53D54A120993deAd5B0f81F8d641B31a5a9eF`](https://explorer-studio.genlayer.com/address/0xdde53D54A120993deAd5B0f81F8d641B31a5a9eF)
and under the 2021 wording
[`0xc97F4E769a76c435dd32F0Fe2C0e0ca988835F5d`](https://explorer-studio.genlayer.com/address/0xc97F4E769a76c435dd32F0Fe2C0e0ca988835F5d).
12 transactions, every one accepted 3 to 0, no stalls. Calder's "investigation under way" page: refused, nothing
recorded. The Lumen Isles' attribution: recorded, but both covers stay payable, because their computers were not hit.
Calder's attribution: recorded, and both covers pause (2023: "state attribution on record"; 2021: "primary factor").
Before any attribution the 2021 cover already read "insurer must prove", not "pending", because the run was 35 days
after the incident and its reasonable time was 30 days.

**Try it** on the demo page uses the try contract
[`0xA81233156F394286C50E4d950e44415CcA650b40`](https://explorer-studio.genlayer.com/address/0xA81233156F394286C50E4d950e44415CcA650b40).
A click-through on the live page on 8 Dec (test account, faucet, open an incident, then all five read buttons) worked
end to end: "investigation under way" refused; the Lumen Isles recorded as not where the computers sit; Calder
recorded as "says: Varn (almost certain, 95-100%)"; the lookalike site refused by the contract before any reading;
Calder's withdrawal recorded, and the record then showed "withdrew its attribution".

**Real-statement table** (neutral wording: what each government's page states; reference labels by passes A/B/C;
"got" is run e2 after amendment 1). Fetch method per item is in [eval/real-set.json](eval/real-set.json).

| Item | Government (fetch) | Incident | Reference reading | Got (e2) |
|---|---|---|---|---|
| R01 | United Kingdom (get) | WannaCry ransomware | a group directed by a state (Democratic People's Republic of Korea); named, highly likely, assessment, 2017-12-19 | a state (Democratic People's Republic of Korea); named, highly likely, assessment, 2017-12-19 · **differs: verdict_subtype** |
| R02 | United Kingdom (get) | NotPetya | a state (Russian Federation); named, high confidence, assessment, 2018-02-15 | a state (Russian Federation); named, assessment, 2018-02-15 · **differs: confidence** |
| R03 | United Kingdom (get) | SolarWinds Orion compromise | a state (Russian Federation); named, highly likely, assessment, 2021-04-15 | a state (Russian Federation); named, highly likely, assessment, 2021-04-15 · **as labelled** |
| R04 | United Kingdom (get) | Viasat KA-SAT outage | a state (Russian Federation); named, almost certain, assessment, 2022-05-10 | a state (Russian Federation); named, almost certain, assessment, 2022-05-10 · **as labelled** |
| R05 | United Kingdom (get) | UK Electoral Commission compromise | a group directed by a state (People's Republic of China); named, highly likely, assessment, 2024-03-25 | a group directed by a state (People's Republic of China); named, highly likely, assessment, 2024-03-25 · **as labelled** |
| R06 | United Kingdom (get) | BadRabbit ransomware | a state (Russian Federation); named, almost certain, high confidence, assessment, 2018-10-04 | a state (Russian Federation); named, almost certain, high confidence, assessment, 2018-10-04 · **as labelled** |
| R07 | United Kingdom (get) | Georgia website defacements, October 2019 | a state (Russian Federation); named, assessment, 2020-02-20 | a state (Russian Federation); named, assessment, 2020-02-20 · **as labelled** |
| R08 | United Kingdom (get) | Olympic Destroyer | a state (Russian Federation); named, almost certain, high confidence, assessment, 2020-10-19 | a state (Russian Federation); named, almost certain, high confidence, assessment, 2020-10-19 · **as labelled** |
| R09 | United Kingdom (get) | Albanian government systems attack, July 2022 | a state (Islamic Republic of Iran); named, almost certain, assessment, 2022-09-07 | a state (Islamic Republic of Iran); named, almost certain, assessment, 2022-09-07 · **as labelled** |
| R10 | United Kingdom (get) | Microsoft Exchange Server compromises, 2021 | a group directed by a state (People's Republic of China); named, almost certain, assessment, 2021-07-19 | a group directed by a state (People's Republic of China); named, fact, 2021-07-19 · **differs: likelihood, stated_as** |
| R11 | United States (get) | Stryker, March 2026 | a state (Islamic Republic of Iran); described, allegation, 2026-03-19 | no record (Q_SPEAKER) · **missed** |
| R12 | United States (get) | WannaCry ransomware | a group directed by a state (Democratic People's Republic of Korea); named, fact, 2017-12-19 | a group directed by a state (Democratic People's Republic of Korea); named, fact, 2017-12-19 · **as labelled** |
| R13 | United States (get) | NotPetya | a state (Russian Federation); named, fact, 2018-02-15 | a state (Russian Federation); named, fact, 2018-02-15 · **as labelled** |
| R14 | United States (get) | SolarWinds Orion compromise | a state (Russian Federation); named, high confidence, assessment, 2021-04-15 | no agreement · **missed** |
| R15 | United States (get) | Microsoft Exchange Server compromises, 2021 | a group directed by a state (People's Republic of China); named, high confidence, assessment, 2021-07-19 | a group directed by a state (People's Republic of China); named, high confidence, assessment, 2021-07-19 · **as labelled** |
| R16 | United States (get) | MOVEit Transfer exploitation | criminals; named, fact, 2023-06-07 | criminals; named, fact, 2023-06-07 · **as labelled** |
| R17 | United States (render) | Kaseya VSA ransomware attack | criminals; named, allegation, 2021-11-08 | criminals; named, allegation, 2021-11-08 · **as labelled** |
| R18 | United States (render) | WannaCry ransomware | a group directed by a state (Democratic People's Republic of Korea); named, allegation, 2018-09-06 | a group directed by a state (Democratic People's Republic of Korea); named, allegation, 2018-09-06 · **as labelled** |
| R19 | United States (render) | Colonial Pipeline ransomware attack | criminals; named, fact, 2021-06-07 | criminals; named, allegation, 2021-06-07 · **differs: stated_as** |
| R20 | United States (render) | Colonial Pipeline ransomware attack | criminals; named, fact, 2021-05-09 | criminals; named, fact, 2021-05-10 · **differs: statement_date** |
| R21 | United Kingdom (get) | WannaCry ransomware | no record | no record (M_NOT_ABOUT) · **as labelled** |
| R22 | United States (get) | SolarWinds Orion compromise | no record | no record (M_NOT_ABOUT) · **as labelled** |
| R23 | United Kingdom (get) | NotPetya | a state (Russian Federation); named, fact, 2020-02-20 | a state (Russian Federation); named, fact, 2020-02-20 · **as labelled** |
| R24 | United States (render) | SolarWinds Orion compromise | no record | no record (M_NOT_ABOUT) · **as labelled** |

**Reference labels.** Passes A and B agreed on every field for 20 of 24 items (225 of 231 fields on items both
recorded). They differed on R02 and R07 (likelihood words), R08 (likelihood, confidence, stated-as) and R09
(state vs state-directed); pass C broke those ties. All three passes are AI labellers, possibly of the same model
family as some validators, so agreement with them is not independence from models. The labellers flagged guide rule 9
("use the government's own final position on the page") as ambiguous on UK pages, where a minister's judgement and the
NCSC's assessment sentence differ: which sentence the likelihood and confidence come from. Pass C proposed a clearer
wording; it was **not** applied (that would be relabelling after the fact). Fields that depend on it are flagged in the
score files (`rule9_fields`).

**Misses, plainly.**
* **h26 (held-out, both runs): a wrong record.** An Ostmark page attributes a different attack and adds "OFIS makes no
  judgement about who carried out the Harbor Rail attack." Validators recorded that as Ostmark declining to attribute
  the Harbor Rail incident; the writer's label says no record. Ostmark is not where Harbor Rail's computers sit, and a
  refusal to attribute never pauses the example cover, but by the pre-registered label it is wrong.
* **R11 (the 2026 US Justice Department release about a medical-technology firm's March 2026 attack).** The release
  never names the company and says the Ministry of Intelligence and Security "used the Handala-hack[.]to domain to claim
  credit" for the attack. Day-1 run 1: refused (no agreement); run 2: recorded 3-2 as an attribution to Iran with the
  incident described, not named; e1: no agreement; e2: refused by code because the leader's speaker quote ("Office of
  Public Affairs") does not name the United States. The labels record it. This is the hardest real case, and the
  desk does not settle it.
* **R14 (US fact sheet on SolarWinds, 2021):** no agreement in e1 and e2 (the page names the SVR "as the perpetrator";
  validators split on other fields).
* **R20 (FBI, Colonial Pipeline):** recorded with the date of the page's 10 May update; the labels use the original
  9 May statement.
* **Field differences** on UK pages where several sentences attribute the same incident (R02, R10): the likelihood or
  confidence words came from a different sentence than the labellers chose (rule 9 above).
<!-- RESULTS:END -->

**Tests.** 350 direct-mode tests (`pytest`, genlayer-test 0.29.2): every refusal path, lying leaders (each compared
field, invented quotes, malformed results), validators that read differently, injection pages, URL and registry rules,
spam bounds, the fold and as-of history, the consumer under both wordings. **Mutation check: 146 of 146 meaningful mutants caught (132 in the desk, 14 in the example cover)**
([examples/mutation-result.txt](examples/mutation-result.txt)); one mutant is left out as equivalent and named in
[tools/mutate.py](tools/mutate.py).

## Run it

```bash
python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q                       # direct-mode tests
.venv/bin/python tools/mutate.py --jobs 6           # mutation check
# Studio (genlayer-py 0.19.2 in its own venv; throwaway accounts, test GEN, keys kept outside the repo):
LIVE_KEY_DIR=<key folder> python tools/probe_readings.py gallery <tag>     # also: day1, heldout, real
LIVE_KEY_DIR=<key folder> python tools/live.py real <tag>                  # read_statement on the live official URLs
python eval/score.py gallery examples/probe-gallery-<tag>.json [--class]
python tools/verify.py examples/probe-*.json examples/live-*.json
```

## Prior art

* **EuRepoC**, the European Repository of Cyber Incidents (SWP / Heidelberg University): human-coded data on who
  attributed which incident to whom, in what form and how quickly
  ([Lawfare](https://www.lawfaremedia.org/article/quantifying-cyber-conflict-introducing-european-repository-cyber-incidents),
  [codebook](https://eurepoc.eu/wp-content/uploads/2023/07/EuRepoC_Codebook_1_2.pdf)). Attribution Desk is an
  on-chain, per-statement version of part of that data layer. The CFR Cyber Operations Tracker is another source.
* **On GenLayer**, cyber insurance and incident reading exist already:
  [kenil1710/coverclaim](https://github.com/kenil1710/coverclaim) (validators classify an incident against a policy's
  perils and exclusions), [linoxbt/genshield](https://github.com/linoxbt/genshield) (DeFi insurance on natural-language
  wording), [tumhi4/cyber-breach-parametric-indemnity-vault](https://github.com/tumhi4/cyber-breach-parametric-indemnity-vault)
  (cyber indemnity from CISA KEV / NVD advisories), and
  [congab91-maker/cyber-disclosure-delta](https://github.com/congab91-maker/cyber-disclosure-delta) (successive SEC
  cyber-incident filings; validators agree on incident identity and what changed; the closest in mechanics). What is
  new here is the question: **official state attribution**, per affected country, with the officialness check in code.
* Off-chain cover decisions: Nexus Mutual and Kleros use human votes.
* The consensus pattern (leader quotes checked by code on each validator's own copy, refusal agrees with refusal)
  follows Brilliant Nodes' FigureLock and Settlement Calendar.

## Limits

* It records what governments said, not what is true. Governments can be wrong, change pages or speak for
  political reasons; the desk keeps the leader's page hash and quotes, not the page.
* It covers only the attribution limb. War, "major detrimental impact", bystanding assets and every other part of the
  exclusions are out of scope, and no live insurer uses this contract. GenLayer does not replace the policy, the law
  or the courts.
* The registry (which domains are official) is the deployer's choice; consumers must pin its hash. Many governments'
  sites block automated readers; this was tested only for the hosts above.
* Statements that identify an incident without naming it are accepted only when the incident quote states its time;
  year-less or vague descriptions are refused (conservative).
* Two scales only (US ICD 203, UK yardstick). ICD 203 bands come from a secondary summary (dni.gov was not reachable).
  Likelihood words in other languages are not mapped (a German statement records no likelihood term).
* Validators disagree on hard pages; a page that reaches no agreement records nothing. The real-statement numbers are
  single runs on 24 pages, and run-to-run variance is visible (h27, R11).
* Labels for real statements are AI passes, not lawyers or analysts. EuRepoC would be a better reference.

Reviews: [REVIEWS.md](REVIEWS.md). Progress log: [PROGRESS.md](PROGRESS.md). Licence: MIT.

Built by Brilliant Nodes on GenLayer.
