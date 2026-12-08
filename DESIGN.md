# Attribution Desk: design

Research only: not legal or insurance advice. The contract records what governments officially said about a cyber
incident. It never decides who carried out an attack and never decides insurance cover.

## 1. The clause it serves, and the wording it anchors on

The current Lloyd's-compliant war and cyber operation exclusions are the **A versions** published by the Lloyd's
Market Association on 18 January 2023 (LMA5564A to LMA5567A). In those versions the insurer's burden of proof stays
the same. The insured and insurer consider "objectively reasonable evidence", which "may include formal or official
attribution by the government of the state in which the computer system affected by the cyber operation is physically
located to another state or those acting at its direction or under its control" (LMA5567A, attribution paragraph;
short extract). The A wording has **no** "primary factor", **no** pending period and **no** time rule. Lloyd's market
bulletin Y5381 (16 Aug 2022) requires stand-alone cyber-attack policies from 31 Mar 2023 to exclude at least war and
catastrophic state-backed attacks; it does not mandate any one LMA clause.

The earlier wording, LMA5567 No. 4 of 25 Nov 2021, did have a time rule: attribution by the location state's
government was the "primary but not exclusive" factor; while attribution was pending no loss was paid; if that
government took an unreasonable time, did not or could not attribute, the insurer had to prove attribution. Attribution
Desk offers this **only as an optional, labelled policy profile in the example consumer** (`LMA5567_2021`).

So the desk records the input both wordings mention, per state where affected computers sit: **what that government
formally or officially said, and when**. Everything that turns this into a cover decision lives in a consumer.

## 2. What validators judge and what code checks

| Question | Who answers |
|---|---|
| Is this URL an official source of government G? | **Code**: exact host and path prefix against G's allowlist in the registry, fixed at deployment |
| Which government speaks on the page? | Validators (model), then **code** requires the URL's government among the speakers and the speaker quote to name it |
| Is the page about **this** incident? NAMED / DESCRIBED / CAMPAIGN / OTHER_INCIDENT / NONE | Validators; **code** requires a NAMED quote to contain one of the incident's names, and a DESCRIBED quote to place it at the incident's time (a written date from 7 days before to 60 days after first seen, or the first-seen month or the next with its year) |
| What does the government attribute? STATE / STATE_DIRECTED / CRIMINAL / DECLINES (recorded); NO_ATTRIBUTION / UNCLEAR (refused) | Validators |
| Which state? | Validators give a code from the registry's closed list; **code** requires the state's name in the attribution **sentence** (the quote widened to its sentence) |
| Likelihood words | **Code** finds them in the attribution sentence (table below); the model is never asked for a probability |
| Confidence level | **Code** finds "high/moderate/medium/low confidence", "highly confident", "high degree of confidence" in the same sentence; categorical, never a probability |
| Stated as fact, as an assessment, or as an allegation? | Validators; **code** forces ASSESSMENT when likelihood or confidence words are present |
| Statement date | Validators give it with a quote; **code** checks the date (with its year) is in the quote, not before the incident, not after today |
| Retraction | Validators (boolean); **code** applies it in the fold |
| Every quote verbatim on the page | **Code**, on each validator's own copy |
| Text addressed to AI readers | **Code** tripwire refuses (narrow list of phrases) |

### Likelihood tables (two scales, kept apart)

The speaking government's registry entry names the scale it publishes (`ICD203`, `PHIA` or `NONE`). A term maps to a
band only on that scale; a term the scale does not have (for example "highly likely" in a US statement) is recorded
with no band. Two different terms in one sentence give MIXED. A term right after "not", "no", "never" or "nor" is
dropped.

| Term | ICD 203 (US) | PHIA yardstick (UK, 24 Mar 2025) |
|---|---|---|
| almost no chance | 1-5% | - |
| remote chance | - | 0-5% (">0 to about 5") |
| very unlikely / highly improbable | 5-20% | - |
| highly unlikely | - | 10-20% |
| unlikely / improbable | 20-45% | 25-35% |
| roughly even chance / odds | 45-55% | - |
| realistic possibility | - | 40-50% ("about 40 to under 50") |
| likely / probable / probably | 55-80% | 55-75% |
| very likely / highly probable | 80-95% | - |
| highly likely | - | 80-90% |
| almost certain(ly) / nearly certain(ly) | 95-99% | 95-100% ("about 95 to under 100") |

ICD 203 bands are from a secondary summary (dni.gov was not reachable from this workspace); PHIA bands from gov.uk.
Confidence is recorded separately (HIGH / MODERATE / LOW / NONE / MIXED) and never turned into a probability. There
is no `min_band` threshold: neither clause has one.

## 3. Consensus

`read_statement` runs one `gl.vm.run_nondet_unsafe`. The leader fetches the page (fetch mode fixed per source:
`get` through the contract's own HTML-to-text, or `render`), asks its model for one JSON reading and runs the code
checks. Each validator: re-checks the leader's result shape; fetches the page itself; runs the code checks on the
**leader's answer** against its own copy (no model), which must give exactly the leader's canonical reading (an
invented quote fails here); then reads the page with its own model and accepts only if its own canonical reading is
identical. Canonical reading: `(government, verdict class, state, match, likelihood term, confidence, stated_as,
retracts, statement day)`, where STATE and STATE_DIRECTED are one class (amendment 1: both clause wordings treat a state
and those acting at its direction or under its control alike). The sub-type and the document type are the leader's
reading: every validator re-checks by code that the leader's own answer gives exactly the leader's whole record, but
does not compare them with its own model's reading. Any refusal agrees with any refusal (asymmetric: recording needs
exact agreement, not recording needs only agreement that nothing should be recorded).

The registry is read from storage once per call and passed on (amendment 2): on Studio a second read of a long string
field in the same call returned corrupted text.

## 4. State

* `registry` (JSON, frozen in the constructor) and `registry_sha256`.
* `incidents`: id to `{config, creator, created_at, config_sha256}`; frozen. Config: name, names (1-8, generic names
  refused), first_seen, location_states (registered governments), description.
* `statements` (append-only), `by_gov` (incident|government to statement list), `inc_govs`, `reads` (every read,
  with refusal code; refusals beyond 20 per incident per hour are counted, not stored).
* Spam bounds: 200 statements per incident, a URL may be read again for an incident after 30 minutes, 20 incidents
  per account on a shared desk, 500 incidents per desk. A statement identical to one already recorded from the same
  URL is not stored again (N_DUPLICATE).
* No admin after deployment, no funds.

## 5. The fold and the views

`position(statements, as_of)` gives one government's position on one incident from the statements recorded by UTC
minute `as_of` (0 = all), applied in the order they were **issued** (statement day, then recording order): an
attribution (STATE, STATE_DIRECTED, CRIMINAL) replaces the position; DECLINES sets it only when there is no
attribution yet, or when it retracts an attribution (WITHDRAWN); a later "we decline" without a retraction leaves an
attribution standing and is counted in `later_declines_ignored`.

Views: `attribution_status(incident, state, as_of)` (reported speech: status, attributed state, match, likelihood
term/band/scale, confidence, stated_as, statement date, days after first seen, URL, whether the state is a location
state), `attribution_statuses(incident, as_of)` (every location state, and every other government that spoke),
`timeline`, `get_incident`, `get_registry`, `get_reads`, `check_preview` (the code checks on a given text and answer,
without web or model), `get_rules` (tables, codes, agreement rule), `totals`.

## 6. Refusal codes

M_NOT_ABOUT, M_NO_ATTRIBUTION, M_UNCLEAR (model); S_SHAPE, S_STATE (schema); Q_NOT_ON_PAGE, Q_SPEAKER, Q_DATE,
Q_INCIDENT, Q_STATE (quote); W_BEFORE_INCIDENT, W_FUTURE (window); F_FETCH, F_EMPTY, F_TOO_LONG (fetch);
I_INJECTION; N_DUPLICATE (record).

## 7. Consumer

`contracts/examples/cyber_cover.py` (ParametricCyberCover) pins the desk's registry hash and the incident's creator and
config hash, lists the location states the insured's computers sit in, and picks a profile. 2023 wording: PAUSED while
a location state's government attributes the incident to a state or a state-directed group, otherwise PAYABLE.
2021 wording: PAUSED on such an attribution (PRIMARY_FACTOR), PAUSED while every location state is silent within
`reasonable_days` of first seen (PENDING), otherwise PAYABLE (INSURER_MUST_PROVE). `accept_described` chooses whether
an attribution that identifies the incident without naming it counts. Bookkeeping only; no money moves.

## 8. Threat model (short)

* A lying leader (wrong field, invented quote) is rejected by validators; tests cover each field.
* A lookalike government site is refused by code before any fetch (exact host, path prefix ending in /).
* A government page that only reports another government's words, or a statement by the attacking state on the
  victim's site, is refused (speaker check).
* Hidden or struck-through text is dropped before reading; text addressed to AI readers trips a refusal.
* An old statement (before the incident) is refused; an older statement read after a newer one never overrides it.
* Incident ids are first come, first served: consumers pin creator and config hash. The registry is the deployer's
  choice: consumers pin its hash, and anyone may deploy a desk with their own registry.
* Not covered: a compromised official website, or a government changing a page after it was read (the desk keeps
  the leader's page hash and quotes, not the page).
