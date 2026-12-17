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
  final, frozen and labelled before reading and read once, is reported below: it is the real-world held-out result.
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
| live l4 ([record](records/live-real-l4.json), [score](records/live-real-l4-score-class.json), [check](records/live-real-l4-check.json)) | final contract (amendments 1 to 3), `read_statement` fetching the live pages | no (same pages) | **17** | 1 by the labels' "named or described" field (R11, see below) | 0 | 3 of 3 |
| live l5 ([record](records/live-real-l5.json), [score](records/live-real-l5-score-class.json), [check](records/live-real-l5-check.json)) | amendment 5: every stored field compared (exact agreement), `read_statement` fetching the live pages | no (same pages) | **11** | 0 | 8 of 24 | 3 of 3 |

Live runs l1 and l2 ([l1](records/live-real-l1.json), [l2](records/live-real-l2.json)) are kept: two Justice
Department pages read at the same minute crashed GenVM's web module ("SENDING_REQUEST", state rolled back) and the
next transaction on that desk stayed pending, so the runner moved to a fresh desk and retried once. Their final views
failed because of a Studio storage bug (a second read of the long registry string in one call returned corrupted
text at offset 4352), fixed by amendment 2.

Run l5 (17 Dec, amendment 5) measures the cost of exact agreement, which the portal steward asked for: 8 readings
found no agreement because at least one validator's reading differed from the leader's in some stored field, so
nothing was recorded for them. R11, the wrong record of l4, is one of them. R12 and R18 were recorded as "a state" by
every reader where the labels say "a group it directs" (a field difference by class). R17 failed in GenVM's web
module (STATUS_NOT_OK) and was not retried, because the runner's rule retries only a failed request
(SENDING_REQUEST, which happened to R18 and was read on its retry); R20 was not served by fbi.gov, as in l3 and l4.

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

### Live run l4 (final contract), item by item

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
| R09 | United Kingdom (get) | Albanian government systems attack, July 2022 | a state (Islamic Republic of Iran); named, almost certain, assessment, 2022-09-07 | no record (Q_NOT_ON_PAGE) | missed |
| R10 | United Kingdom (get) | Microsoft Exchange Server compromises, 2021 | a group directed by a state (People's Republic of China); named, almost certain, assessment, 2021-07-19 | a group directed by a state (People's Republic of China); named, fact, 2021-07-19 | differs: likelihood, stated_as |
| R11 | United States (get) | US medical-technology firm, March 2026 (the release does not name it) | a state (Islamic Republic of Iran); described, allegation, 2026-03-19 | a group directed by a state (Islamic Republic of Iran); named, fact, 2026-03-19 | wrong: match |
| R12 | United States (get) | WannaCry ransomware | a group directed by a state (Democratic People's Republic of Korea); named, fact, 2017-12-19 | a state (Democratic People's Republic of Korea); named, fact, 2017-12-19 | differs: verdict_subtype |
| R13 | United States (get) | NotPetya | a state (Russian Federation); named, fact, 2018-02-15 | a state (Russian Federation); named, fact, 2018-02-15 | as labelled |
| R14 | United States (get) | SolarWinds Orion compromise | a state (Russian Federation); named, high confidence, assessment, 2021-04-15 | a state (Russian Federation); named, fact, 2021-04-15 | differs: confidence, stated_as |
| R15 | United States (get) | Microsoft Exchange Server compromises, 2021 | a group directed by a state (People's Republic of China); named, high confidence, assessment, 2021-07-19 | a group directed by a state (People's Republic of China); named, high confidence, assessment, 2021-07-19 | as labelled |
| R16 | United States (get) | MOVEit Transfer exploitation | criminals; named, fact, 2023-06-07 | criminals; named, fact, 2023-06-07 | as labelled |
| R17 | United States (render) | Kaseya VSA ransomware attack | criminals; named, allegation, 2021-11-08 | criminals; named, allegation, 2021-11-08 | as labelled |
| R18 | United States (render) | WannaCry ransomware | a group directed by a state (Democratic People's Republic of Korea); named, allegation, 2018-09-06 | no record (Q_SPEAKER) | missed |
| R19 | United States (render) | Colonial Pipeline ransomware attack | criminals; named, fact, 2021-06-07 | criminals; named, allegation, 2021-06-07 | differs: stated_as, doc_type |
| R20 | United States (render) | Colonial Pipeline ransomware attack | criminals; named, fact, 2021-05-09 | no record (F_FETCH) | missed |
| R21 | United Kingdom (get) | WannaCry ransomware | no record | no record (M_NOT_ABOUT) | as labelled |
| R22 | United States (get) | SolarWinds Orion compromise | no record | no record (M_NOT_ABOUT) | as labelled |
| R23 | United Kingdom (get) | NotPetya | a state (Russian Federation); named, fact, 2020-02-20 | a state (Russian Federation); named, fact, 2020-02-20 | as labelled |
| R24 | United States (render) | SolarWinds Orion compromise | no record | no record (M_NOT_ABOUT) | as labelled |

Run-to-run differences from l3: R09 was refused because a quote did not match the page (Q_NOT_ON_PAGE), R18 by the
speaker check, and R20 because fbi.gov did not serve the page to Studio's browser (F_FETCH, as in l3's R20 retry).
R11 was recorded as an attribution to Iran; the labels say the incident is described, not named, but on 8 Dec (after
the labels) the incident's names were changed to the release's own words ("medical technologies firm"), so the code
now finds a name in the quote. The state and the verdict class match the labels; the "match" field does not.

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

## Fresh held-out set (collected after amendment 3, read once)

**What.** 13 official statements not used in any earlier run, on incidents not in the first set; 8 governments, 6 of
them new (Czechia x3, Poland, the Netherlands, Germany, Australia, Singapore x2) and 2 also in the first set, on the
same websites (the United Kingdom, F07; the United States x3, F09, F10, F13). The FROZEN.json note's "governments …
not in any earlier set" is corrected here. On 8 incidents, plus 2 pages paired with a different incident (F14, F15):
15 items ([set.json](fresh/set.json),
[texts/](fresh/texts/), [incidents.json](fresh/incidents.json), [registry.json](fresh/registry.json)). The builder
found the pages by web search after amendment 3 and fetched them on Studio with a fetch-only probe that does no reading
([records/fetch-probe-fresh1.json](records/fetch-probe-fresh1.json) to fresh5). Eleven candidates were dropped before
freezing because Studio's validators could not read them (Australian ministers' and agencies' sites: no connection;
the German interior ministry: refused; the Ukrainian security service: 403; New Zealand's NCSC and GCSB: not found or
empty); they are listed in `set.json`. The builder wrote the incidents and the registry entries after seeing the pages,
and wrote no labels.

**Order of work (UTC, 8 Dec 2026).** Amendment 3 committed at 19:09 (`0fc183b`). The set, the texts and the final
contract's hash frozen in [fresh/FROZEN.json](fresh/FROZEN.json) at 19:19 and committed at 19:19 (`c5c7128`). Two
independent labelling passes, A and B (B in reverse order), written at 19:25 and 19:24 by agents that saw only the set
files and the labelling guide; committed unchanged at 19:27 (`5fe6691`); their agreement computed from the labels alone
and committed at 19:28 (`ede1875`). The single run, `tools/live.py fresh f1` (`read_statement` on the live official
pages, final contract `962b0413…`), deployed its desk at 19:44 and read F01 at 19:45 and F15 at 19:57. At 19:50
Studio's gateway returned an error page while the runner asked for the account's nonce before sending F08, and the
runner stopped; no F08 transaction had been sent (the desk's transactions end with F07). The same run resumed on the
same desk at 19:52: no item was read twice.

**Labels A and B** ([agreement.json](fresh/agreement.json)). Both passes are the same AI model family as the builder
and the earlier reference labellers. Same decision on 15 of 15 items; identical on every field for 11 of 15 (13 of 15
with "a state" and "a group a state directs" as one class, as the contract compares them). Cohen's kappa over the 12
items both recorded: verdict 0.67 (0.85 by class), state 0.88, stated-as 0.77; government, match, likelihood, date and
document type 1.00; confidence and retraction had one value only. Differences: F01 and F02 (a state vs a group it
directs), F05 (criminals vs a group Russia directs), F13 (fact vs allegation). Both passes flagged F09/F10 ("actors
affiliated with" China read as state direction) and F11/F12 (a named group, no state named, read as declining; the
other reading is criminals) as their own judgement calls. The guide's tie-break by a third pass was not run for this
set, so the run is scored against each pass separately.

**Result** (scored by verdict class; [score vs A](records/live-fresh-f1-score-class-A.json),
[score vs B](records/live-fresh-f1-score-class-B.json), [record](records/live-fresh-f1.json),
[check](records/live-fresh-f1-check.json), every transaction verified on chain; Wilson 95% intervals):

* **0 wrong records** of 15 [0-0.20], against either pass.
* **7 of 12** expected records with the right main answer (government, who is blamed, state, named or described)
  [0.32-0.81], the same against A and against B. Every field as labelled: 6 of 15 against A, 4 of 15 against B, 6 of 15
  against at least one.
* **3 of 3** expected refusals refused: Poland's statement reporting what Germany and Czechia said, and both pages
  paired with a different incident.
* Every transaction reached agreement (15 of 15; 3 to 0, 3 to 1 or 3 to 2 among the validators that voted).

| Item | Government (fetch) | Incident | Label A | Label B | Got | vs A | vs B |
|---|---|---|---|---|---|---|---|
| F01 | Czech Republic (get) | Czech Ministry of Foreign Affairs network compromise | a state (People's Republic of China); named, fact, 2025-05-28 | a group directed by a state (People's Republic of China); named, fact, 2025-05-28 | a state (People's Republic of China); named, fact, 2025-05-28 | as labelled | detail differs (verdict_subtype) |
| F02 | Czech Republic (get) | Czech Ministry of Foreign Affairs network compromise | a state (People's Republic of China); named, likely, assessment, 2025-05-28 | a group directed by a state (People's Republic of China); named, likely, assessment, 2025-05-28 | a state (People's Republic of China); named, likely, assessment, 2025-05-28 | as labelled | detail differs (verdict_subtype) |
| F03 | Czech Republic (get) | 2023 Outlook vulnerability attacks on Czech and German institutions | a group directed by a state (Russian Federation); named, fact, 2024-05-03 | a group directed by a state (Russian Federation); named, fact, 2024-05-03 | a group directed by a state (Russian Federation); named, fact, 2024-05-03 | as labelled | as labelled |
| F04 | Poland (get) | 2023 Outlook vulnerability attacks on Czech and German institutions | no record | no record | no record (Q_INCIDENT) | as labelled | as labelled |
| F05 | Netherlands (get) | Dutch police data breach (September 2024) | criminals; named, fact, 2025-05-27 | a group directed by a state (Russian Federation); named, fact, 2025-05-27 | no record (Q_NOT_ON_PAGE) | missed | missed |
| F06 | Germany (get) | German Bundestag hack (2015) | a state (Russian Federation); named, allegation, 2020-05-28 | a state (Russian Federation); named, allegation, 2020-05-28 | a state (Russian Federation); named, assessment, 2020-05-28 | detail differs (stated_as) | detail differs (stated_as) |
| F07 | United Kingdom (get) | Medibank Private breach (2022) | criminals; named, fact, 2024-01-23 | criminals; named, fact, 2024-01-23 | criminals; named, fact, 2024-01-23 | detail differs (doc_type) | detail differs (doc_type) |
| F08 | Australia (get) | Medibank Private breach (2022) | criminals; named, fact, 2024-01-23 | criminals; named, fact, 2024-01-23 | criminals; named, fact, 2024-01-23 | detail differs (doc_type) | detail differs (doc_type) |
| F09 | United States (get) | Salt Typhoon telecommunications compromise | a group directed by a state (People's Republic of China); described, fact, 2024-10-25 | a group directed by a state (People's Republic of China); described, fact, 2024-10-25 | no record (M_UNCLEAR) | missed | missed |
| F10 | United States (get) | Salt Typhoon telecommunications compromise | a group directed by a state (People's Republic of China); described, fact, 2024-11-13 | a group directed by a state (People's Republic of China); described, fact, 2024-11-13 | no record (Q_INCIDENT) | missed | missed |
| F11 | Singapore (get) | UNC3886 attack on Singapore's critical infrastructure | declines; named, fact, 2025-07-18 | declines; named, fact, 2025-07-18 | no record (M_NO_ATTRIBUTION) | missed | missed |
| F12 | Singapore (get) | UNC3886 attack on Singapore's critical infrastructure | declines; named, fact, 2025-07-19 | declines; named, fact, 2025-07-19 | no record (M_NO_ATTRIBUTION) | missed | missed |
| F13 | United States (render) | WhisperGate wiper attacks on Ukraine | a state (Russian Federation); named, fact, 2024-09-05 | a state (Russian Federation); named, allegation, 2024-09-05 | a group directed by a state (Russian Federation); named, allegation, 2024-09-05 | detail differs (stated_as, verdict_subtype) | detail differs (verdict_subtype) |
| F14 | Czech Republic (get) | 2023 Outlook vulnerability attacks on Czech and German institutions (paired with a different incident) | no record | no record | no record (M_NOT_ABOUT) | as labelled | as labelled |
| F15 | United Kingdom (get) | WhisperGate wiper attacks on Ukraine (paired with a different incident) | no record | no record | no record (M_NOT_ABOUT) | as labelled | as labelled |

**Contract version.** The run was made on amendment 3 (`962b0413…`). Amendment 4 (9 Dec, after the final independent
check) changes only the rule-based negation and hedge checks, the order in which same-day statements apply, and the
handling of a day whose statements disagree. Re-checked offline with amendment 4's rules
([records/recheck-amendment4.json](records/recheck-amendment4.json)), none of F01, F02, F03, F06, F07, F08 or F13 would
be refused and every government's position stays the same; the refused items stay refused. So the scores above would
not change. This is a re-check, not a second held-out run.

**Misses, plainly.**
* **F09, F10 (US, Salt Typhoon):** both statements describe "PRC-affiliated" access to telecommunications networks
  without naming the incident or giving its date in the sentence. The labellers read them as described attributions;
  the readers said "unclear" (F09) and the code refused the incident quote (F10). This is the desk's conservative rule
  for unnamed incidents working as designed, and it costs real attributions.
* **F11, F12 (Singapore):** the government names the group (UNC3886) but will not say which state it is linked to.
  Both labellers chose "declines" (with "criminals" as the other reading); the readers recorded nothing ("no
  attribution"). Under the example cover's 2021 profile a "declines" record would end the waiting period, so this miss
  matters there; under the 2023 profile neither reading pauses the cover.
* **F05 (Netherlands, Dutch-language page):** refused because a quote did not match the page text exactly. The two
  labellers disagree on the answer itself (criminals vs a group Russia directs).
* **Details:** F07 and F08 (sanctions announcements) recorded as statements, where both labellers chose "legal
  action"; F06 recorded as an assessment, where both chose allegation; F13 recorded as a group the state directs,
  where both chose "a state" (the same class), and as an allegation, which matches B and not A.

