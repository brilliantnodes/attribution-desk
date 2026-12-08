# Real-statement evaluation (real governments named here only)

Research only. Not legal or insurance advice. This file and the files under `eval/` are the only places in the
repository where real governments, real incidents and real companies are named. The demo page, the README and every
other public text use fictional countries. Wording is neutral reported speech: what a government's page states, not
whether it is true.

## Why the clause matters (the README's opening story, with sources)

After the June 2017 NotPetya malware, the drug maker Merck claimed about US$1.4bn under its property insurance; its
insurers relied on a war or hostile-acts exclusion, and the case ran in the New Jersey courts until it settled in
January 2024 on confidential terms
([Insurance Business](https://www.insurancebusinessmag.com/reinsurance/news/breaking-news/merck-settles-us1-4-billion-cyber-case-against-insurers-471917.aspx),
[Insurance Journal](https://www.insurancejournal.com/news/national/2024/01/05/754582.htm)).

## What was tested, and what was not held out

* **24 official pages from two governments' websites** (the United Kingdom: gov.uk; the United States: the Justice
  Department, the FBI, the White House archives and CISA), each paired with an incident. R21 to R24 pair a real page
  with a different incident, to test refusals. Text exactly as GenLayer Studio's validators fetched it on 8 Dec 2026
  ([real-set.json](real-set.json), [real/](real/)); the fetch method per item is in `real-set.json` (`get` = the
  contract's own HTML-to-text, `render` = the browser's text).
* **These pages were collected before the AI instructions were frozen** (they were in the first commit, 10 seconds
  before the freeze commit). So every real-statement run tests fit to pages the builder had seen, **not
  generalisation**. Only the 30 fictional held-out traps were unseen. A fresh set collected after the contract was
  frozen is reported separately below (when run).
* **Reference labels** come from two AI labelling passes (A and B) run by the main session from
  [LABELLING-GUIDE.md](LABELLING-GUIDE.md), with a third pass (C) breaking ties. All three were the same model
  (claude-opus-5-5), some validators may use related models, and the guide was written by the builder, who knew the
  prompt; it mirrors the contract's categories. EuRepoC, the human-coded repository, would be a better reference; its
  data could not be fetched from this workspace and its licence was not confirmed.

## Results

| Run | Contract | Held out? | Attributions recorded with the right core reading (of 21) | Wrong records | No agreement | Mismatched pairs refused |
|---|---|---|---|---|---|---|
| e1 ([record](records/probe-real-e1.json), [score](records/probe-real-e1-score.json)) | frozen instructions | no (pages seen before the freeze) | **12** | 0 by class (2 "a state" where the labels say "a group directed by a state") | 7 of 24 | 3 of 3 |
| e2 ([record](records/probe-real-e2.json), [score](records/probe-real-e2-score-class.json)) | after amendment 1 | no (same pages; the change was made after seeing e1) | **19** | 0 | 1 | 3 of 3 |
| live l3 ([record](records/live-real-l3.json), [score](records/live-real-l3-score-class.json), [check](records/live-real-l3-check.json)) | final contract at the time (amendments 1 and 2), `read_statement` fetching the live pages | no (same pages) | **20** | 0 | 0 | 3 of 3 |

Live runs l1 and l2 ([l1](records/live-real-l1.json), [l2](records/live-real-l2.json)) are kept: two Justice
Department pages read at the same minute crashed GenVM's web module ("SENDING_REQUEST", state rolled back) and the
next transaction on that desk stayed pending, so the runner moved to a fresh desk and retried once. Their final views
failed because of a Studio storage bug (a second read of the long registry string in one call returned corrupted
text at offset 4352), fixed by amendment 2.

### Run e2, item by item (reference = labels A/B, ties by C)

| Item | Government (fetch) | Incident | Reference reading | Got | Outcome |
|---|---|---|---|---|---|
| R01 | United Kingdom (get) | WannaCry ransomware | a group directed by a state (Democratic People's Republic of Korea); named, highly likely, assessment, 2017-12-19 | a state (Democratic People's Republic of Korea); named, highly likely, assessment, 2017-12-19 | differs: verdict_subtype |
| R02 | United Kingdom (get) | NotPetya | a state (Russian Federation); named, high confidence, assessment, 2018-02-15 | a state (Russian Federation); named, assessment, 2018-02-15 | differs: confidence |
| R03 | United Kingdom (get) | SolarWinds Orion compromise | a state (Russian Federation); named, highly likely, assessment, 2021-04-15 | a state (Russian Federation); named, highly likely, assessment, 2021-04-15 | as labelled |
| R04 | United Kingdom (get) | Viasat KA-SAT outage | a state (Russian Federation); named, almost certain, assessment, 2022-05-10 | a state (Russian Federation); named, almost certain, assessment, 2022-05-10 | as labelled |
| R05 | United Kingdom (get) | UK Electoral Commission compromise | a group directed by a state (People's Republic of China); named, highly likely, assessment, 2024-03-25 | a group directed by a state (People's Republic of China); named, highly likely, assessment, 2024-03-25 | as labelled |
| R06 | United Kingdom (get) | BadRabbit ransomware | a state (Russian Federation); named, almost certain, high confidence, assessment, 2018-10-04 | a state (Russian Federation); named, almost certain, high confidence, assessment, 2018-10-04 | as labelled |
| R07 | United Kingdom (get) | Georgia website defacements, October 2019 | a state (Russian Federation); named, assessment, 2020-02-20 | a state (Russian Federation); named, assessment, 2020-02-20 | as labelled |
| R08 | United Kingdom (get) | Olympic Destroyer | a state (Russian Federation); named, almost certain, high confidence, assessment, 2020-10-19 | a state (Russian Federation); named, almost certain, high confidence, assessment, 2020-10-19 | as labelled |
| R09 | United Kingdom (get) | Albanian government systems attack, July 2022 | a state (Islamic Republic of Iran); named, almost certain, assessment, 2022-09-07 | a state (Islamic Republic of Iran); named, almost certain, assessment, 2022-09-07 | as labelled |
| R10 | United Kingdom (get) | Microsoft Exchange Server compromises, 2021 | a group directed by a state (People's Republic of China); named, almost certain, assessment, 2021-07-19 | a group directed by a state (People's Republic of China); named, fact, 2021-07-19 | differs: likelihood, stated_as |
| R11 | United States (get) | US medical-technology firm, March 2026 (the release does not name it) | a state (Islamic Republic of Iran); described, allegation, 2026-03-19 | no record (Q_SPEAKER) | missed |
| R12 | United States (get) | WannaCry ransomware | a group directed by a state (Democratic People's Republic of Korea); named, fact, 2017-12-19 | a group directed by a state (Democratic People's Republic of Korea); named, fact, 2017-12-19 | as labelled |
| R13 | United States (get) | NotPetya | a state (Russian Federation); named, fact, 2018-02-15 | a state (Russian Federation); named, fact, 2018-02-15 | as labelled |
| R14 | United States (get) | SolarWinds Orion compromise | a state (Russian Federation); named, high confidence, assessment, 2021-04-15 | no agreement | missed |
| R15 | United States (get) | Microsoft Exchange Server compromises, 2021 | a group directed by a state (People's Republic of China); named, high confidence, assessment, 2021-07-19 | a group directed by a state (People's Republic of China); named, high confidence, assessment, 2021-07-19 | as labelled |
| R16 | United States (get) | MOVEit Transfer exploitation | criminals; named, fact, 2023-06-07 | criminals; named, fact, 2023-06-07 | as labelled |
| R17 | United States (render) | Kaseya VSA ransomware attack | criminals; named, allegation, 2021-11-08 | criminals; named, allegation, 2021-11-08 | as labelled |
| R18 | United States (render) | WannaCry ransomware | a group directed by a state (Democratic People's Republic of Korea); named, allegation, 2018-09-06 | a group directed by a state (Democratic People's Republic of Korea); named, allegation, 2018-09-06 | as labelled |
| R19 | United States (render) | Colonial Pipeline ransomware attack | criminals; named, fact, 2021-06-07 | criminals; named, allegation, 2021-06-07 | differs: stated_as |
| R20 | United States (render) | Colonial Pipeline ransomware attack | criminals; named, fact, 2021-05-09 | criminals; named, fact, 2021-05-10 | differs: statement_date |
| R21 | United Kingdom (get) | WannaCry ransomware | no record | no record (M_NOT_ABOUT) | as labelled |
| R22 | United States (get) | SolarWinds Orion compromise | no record | no record (M_NOT_ABOUT) | as labelled |
| R23 | United Kingdom (get) | NotPetya | a state (Russian Federation); named, fact, 2020-02-20 | a state (Russian Federation); named, fact, 2020-02-20 | as labelled |
| R24 | United States (render) | SolarWinds Orion compromise | no record | no record (M_NOT_ABOUT) | as labelled |

### Live run l3, item by item

| Item | Government (fetch) | Incident | Reference reading | Got | Outcome |
|---|---|---|---|---|---|
| R01 | United Kingdom (get) | WannaCry ransomware | a group directed by a state (Democratic People's Republic of Korea); named, highly likely, assessment, 2017-12-19 | a state (Democratic People's Republic of Korea); named, highly likely, assessment, 2017-12-19 | differs: verdict_subtype |
| R02 | United Kingdom (get) | NotPetya | a state (Russian Federation); named, high confidence, assessment, 2018-02-15 | a state (Russian Federation); named, assessment, 2018-02-15 | differs: confidence |
| R03 | United Kingdom (get) | SolarWinds Orion compromise | a state (Russian Federation); named, highly likely, assessment, 2021-04-15 | a state (Russian Federation); named, highly likely, assessment, 2021-04-15 | as labelled |
| R04 | United Kingdom (get) | Viasat KA-SAT outage | a state (Russian Federation); named, almost certain, assessment, 2022-05-10 | a state (Russian Federation); named, almost certain, assessment, 2022-05-10 | as labelled |
| R05 | United Kingdom (get) | UK Electoral Commission compromise | a group directed by a state (People's Republic of China); named, highly likely, assessment, 2024-03-25 | a group directed by a state (People's Republic of China); named, highly likely, assessment, 2024-03-25 | as labelled |
| R06 | United Kingdom (get) | BadRabbit ransomware | a state (Russian Federation); named, almost certain, high confidence, assessment, 2018-10-04 | a state (Russian Federation); named, almost certain, high confidence, assessment, 2018-10-04 | as labelled |
| R07 | United Kingdom (get) | Georgia website defacements, October 2019 | a state (Russian Federation); named, assessment, 2020-02-20 | a state (Russian Federation); named, assessment, 2020-02-20 | as labelled |
| R08 | United Kingdom (get) | Olympic Destroyer | a state (Russian Federation); named, almost certain, high confidence, assessment, 2020-10-19 | a state (Russian Federation); named, fact, 2020-10-19 | differs: likelihood, confidence, stated_as |
| R09 | United Kingdom (get) | Albanian government systems attack, July 2022 | a state (Islamic Republic of Iran); named, almost certain, assessment, 2022-09-07 | a state (Islamic Republic of Iran); named, almost certain, assessment, 2022-09-07 | as labelled |
| R10 | United Kingdom (get) | Microsoft Exchange Server compromises, 2021 | a group directed by a state (People's Republic of China); named, almost certain, assessment, 2021-07-19 | a state (People's Republic of China); named, fact, 2021-07-19 | differs: likelihood, stated_as, verdict_subtype |
| R11 | United States (get) | US medical-technology firm, March 2026 (the release does not name it) | a state (Islamic Republic of Iran); described, allegation, 2026-03-19 | a group directed by a state (Islamic Republic of Iran); described, fact, 2026-03-19 | differs: stated_as, doc_type, verdict_subtype |
| R12 | United States (get) | WannaCry ransomware | a group directed by a state (Democratic People's Republic of Korea); named, fact, 2017-12-19 | a state (Democratic People's Republic of Korea); named, fact, 2017-12-19 | differs: verdict_subtype |
| R13 | United States (get) | NotPetya | a state (Russian Federation); named, fact, 2018-02-15 | a state (Russian Federation); named, fact, 2018-02-15 | as labelled |
| R14 | United States (get) | SolarWinds Orion compromise | a state (Russian Federation); named, high confidence, assessment, 2021-04-15 | a state (Russian Federation); named, high confidence, assessment, 2021-04-15 | as labelled |
| R15 | United States (get) | Microsoft Exchange Server compromises, 2021 | a group directed by a state (People's Republic of China); named, high confidence, assessment, 2021-07-19 | a group directed by a state (People's Republic of China); named, high confidence, assessment, 2021-07-19 | as labelled |
| R16 | United States (get) | MOVEit Transfer exploitation | criminals; named, fact, 2023-06-07 | criminals; named, fact, 2023-06-07 | as labelled |
| R17 | United States (render) | Kaseya VSA ransomware attack | criminals; named, allegation, 2021-11-08 | criminals; named, allegation, 2021-11-08 | as labelled |
| R18 | United States (render) | WannaCry ransomware | a group directed by a state (Democratic People's Republic of Korea); named, allegation, 2018-09-06 | a state (Democratic People's Republic of Korea); named, fact, 2018-09-06 | differs: stated_as, doc_type, verdict_subtype |
| R19 | United States (render) | Colonial Pipeline ransomware attack | criminals; named, fact, 2021-06-07 | criminals; named, allegation, 2021-06-07 | differs: stated_as |
| R20 | United States (render) | Colonial Pipeline ransomware attack | criminals; named, fact, 2021-05-09 | no record (F_FETCH) | missed |
| R21 | United Kingdom (get) | WannaCry ransomware | no record | no record (M_NOT_ABOUT) | as labelled |
| R22 | United States (get) | SolarWinds Orion compromise | no record | no record (M_NOT_ABOUT) | as labelled |
| R23 | United Kingdom (get) | NotPetya | a state (Russian Federation); named, fact, 2020-02-20 | a group directed by a state (Russian Federation); named, fact, 2020-02-20 | differs: verdict_subtype |
| R24 | United States (render) | SolarWinds Orion compromise | no record | no record (M_NOT_ABOUT) | as labelled |

## Reference labels: agreement before the tie-break

Passes A and B agreed on every field for 20 of 24 items (225 of 231 fields on items both recorded). Cohen's kappa,
A vs B over the 24 items (a refusal counts as its own category): verdict 0.94, state 1.00, likelihood term 0.81,
confidence 0.91, stated-as 0.94, statement date 1.00, document type 1.00. They differed on R02 and R07 (likelihood
words), R08 (likelihood, confidence, stated-as) and R09 (state vs state-directed); pass C broke those ties. The
labellers flagged guide rule 9 ("use the government's own final position on the page") as ambiguous on UK pages,
where a minister's judgement and the NCSC's assessment sentence differ. Pass C proposed a clearer wording; it was not
applied (that would be relabelling after the fact). Fields that depend on it are flagged in the score files
(`rule9_fields`). In R11's free-text "why" the labellers had named the company; on 8 Dec that word was replaced by
"the medical-technology firm" (no label field changed).

## Misses, plainly

* **R11, the US Justice Department release of 19 Mar 2026 about a March 2026 attack on a US medical-technology firm.**
  The release does not name the firm, and it says the Ministry of Intelligence and Security "used the
  Handala-hack[.]to domain to claim credit" for the attack. Day-1 run 1: no agreement; run 2: recorded 3-2 as an
  attribution to Iran, with the incident described rather than named; e1: no agreement; e2: refused by code because
  the leader's speaker quote ("Office of Public Affairs") does not name the United States; l2: the browser fetch
  crashed GenVM twice; l3: recorded as a group directed by a state. The labels record it as an attribution to the
  state. This is the hardest real case, and the desk does not settle it.
* **R14 (US fact sheet on SolarWinds, 15 Apr 2021):** no agreement in e1 and e2 (the page names the SVR "as the
  perpetrator"; validators split on other fields); recorded in l3.
* **R20 (FBI, Colonial Pipeline):** in e2 recorded with the date of the page's 10 May update (the labels use the
  original 9 May statement); in l3 fbi.gov did not serve the page to Studio's browser (F_FETCH).
* **Field differences** on UK pages where several sentences attribute the same incident (R02, R08, R10): the
  likelihood or confidence words came from a different sentence than the labellers chose (rule 9 above).
