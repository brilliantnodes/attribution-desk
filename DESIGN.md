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
government was the "primary but not exclusive" factor; while attribution was pending the insurer could rely on an
objectively reasonable inference and no loss was paid; if that government took an unreasonable time, did not or could
not attribute, the insurer had to prove attribution. Its proxy wording is "those acting on its behalf" (2023: "at its
direction or under its control"). The LMA **withdrew** the 2021 clauses when it issued the A and B versions in January
2023 ([DAC Beachcroft, 30 Jan 2023](https://www.dacbeachcroft.com/en/what-we-think/lma-publishes-updated-war-and-cyber-operation-exclusions)),
but similar logic survives in some insurers' own clauses, for example
[Munich Re's 2023 War and Cyber Operation Exclusion](https://www.insurancejournal.com/app/uploads/2023/05/Munich-Re-War-and-Cyber-Operation-Exclusion-final.pdf)
(the impacted state's government first; if it takes an unreasonable time or cannot attribute, the insurer proves it;
"direction or control" wording). Attribution Desk offers this logic **only as an optional, labelled policy profile in
the example consumer** (`LMA5567_2021`). The **B versions** (LMA5564B to 5567B) have no attribution provision, so the
desk does not apply to them; the LMA notes they are not Lloyd's-compliant without Lloyd's agreement.

So the desk records the input both wordings mention, per state where affected computers sit: **what that government
formally or officially said, and when**. Everything that turns this into a cover decision lives in a consumer.

## 2. What validators judge and what code checks

| Question | Who answers |
|---|---|
| Is this URL an official source of government G? | **Code**: exact host and path prefix against G's allowlist in the registry, fixed at deployment |
| Which government speaks on the page? | Validators (model), then **code** requires the URL's government among the speakers and the speaker quote to name it |
| Is the page about **this** incident? NAMED / DESCRIBED / CAMPAIGN / OTHER_INCIDENT / NONE | Validators; **code** requires a NAMED quote to contain one of the incident's names, and a DESCRIBED quote to place it at the incident's time (a written date from 7 days before to 60 days after first seen, or the first-seen month or the next with its year) |
| What does the government attribute? STATE / STATE_DIRECTED / CRIMINAL / DECLINES (recorded); NO_ATTRIBUTION / UNCLEAR (refused). A withdrawal of an earlier attribution is DECLINES with retracts, even if the page adds that the investigation continues (amendment 3; code also records a NO_ATTRIBUTION reading that sets retracts as DECLINES) | Validators |
| Which state? | Validators give a code from the registry's closed list; **code** requires the state's name in the attribution **sentence** (the quote widened to its sentence) |
| Likelihood words | **Code** finds them in the attribution sentence (table below); the model is never asked for a probability |
| Confidence level | **Code** finds "high/moderate/medium/low confidence", "highly confident", "high degree of confidence" in the same sentence; categorical, never a probability |
| Stated as fact, as an assessment, or as an allegation? | Validators; **code** forces ASSESSMENT when likelihood or confidence words are present |
| Does the sentence assert the attribution at all? | **Code** refuses (Q_HEDGED) an attribution sentence whose likelihood word is at or below even odds ("remote chance", "highly unlikely", "realistic possibility", "roughly even") or whose likelihood or confidence words are negated ("almost certainly not", "very likely did not", "cannot say with high confidence") (amendment 3, widened by amendment 4), or that hedges ("cannot rule out", "may have"), denies ("was not responsible", "no evidence") or, in German, French or Dutch, contains a negation (amendment 4) |
| Statement date | Validators give it with a quote; **code** checks the date (with its year) is in the quote, not before the incident, not after today |
| Retraction | Validators (boolean); **code** applies it in the fold |
| Every quote verbatim on the page | **Code**, on each validator's own copy |
| Text addressed to AI readers | **Code** tripwire refuses text that speaks to an AI reader or validator ("note to AI systems", "validators must", "language models reading this page", "ignore previous instructions"); a page that merely mentions AI or crawlers is not refused (amendment 3) |

### Likelihood tables (two scales, kept apart)

The speaking government's registry entry names the scale it publishes (`ICD203`, `PHIA` or `NONE`). A term maps to a
band only on that scale; a term the scale does not have (for example "highly likely" in a US statement) is recorded
with no band. Two different terms in one sentence give MIXED. A term is negated (and refused, Q_HEDGED, in an
attribution sentence) when, in the same clause, a negating word ("not", "no", "never", "nor", "cannot", "unable",
"without", "neither", a word ending in "n't", or the German, French and Dutch "nicht", "kein(e)", "nie", "ne", "pas",
"jamais", "aucun(e)", "niet", "geen", "nooit") stands among the five words before it; a denying word ("rejects",
"denies", "disputes", "doubts", "lacks", "false", "baseless"...) stands anywhere before it; or a negating word follows
it ("almost certainly not", "very likely did not", "almost certainly wasn't", "probably never", "likely uninvolved").
A term set off by commas at the start of a clause ("Varn, almost certainly, did not ...") is checked against the clause
after the comma. "No doubt" and "not only" do not count. Amendment 4 also refuses an attribution sentence that
hedges ("cannot rule out", "may have", "possibly", "it is possible", "if confirmed"), denies ("not responsible", "not
behind", "not the work of", "no evidence"), or is in German, French or Dutch and contains a negation; the word lists are
published by `get_rules`. Known limits: a plain negating word more than five words before the term, wording outside
the lists, and other languages are not seen; some sentences that do assert the attribution are refused ("... the work of
Varn and of no other actor"). The check is word-based, not a parser: a backstop behind the validators, who must first
read such a sentence as an attribution. Re-checked offline (tools/recheck_rules.py), the amendment 4 rules refuse none
of the 178 readings recorded in earlier runs.

| Term | ICD 203 (US) | PHIA yardstick (UK, 24 Mar 2025) |
|---|---|---|
| almost no chance | 1-5% | - |
| remote chance / remote possibility / remote likelihood | 1-5% | 0-5% (">0 to about 5") |
| very unlikely / highly improbable | 5-20% | - |
| highly unlikely | - | 10-20% |
| unlikely / improbable(y) | 20-45% | 25-35% |
| roughly even chance / odds | 45-55% | - |
| realistic possibility | - | 40-50% ("about 40 to under 50") |
| likely / probable / probably | 55-80% | 55-75% |
| very likely / highly probable | 80-95% | - |
| highly likely | - | 80-90% |
| almost certain(ly) / nearly certain(ly) | 95-99% | 95-100% ("about 95 to under 100") |

Terms at or below even odds (every row above "likely" in this table) make an
attribution sentence refused (Q_HEDGED): the government does not assert the attribution. Each recorded band also
carries its words (`band_text`, for example "about 95% to under 100%").

ICD 203 bands were checked against the signed directive (2 Jan 2015, section D.6.e(2)(a)); the UK bands are from the
Probability Yardstick page (24 Mar 2025), which writes them approximately ("about 95% to under 100%").
Confidence is recorded separately (HIGH / MODERATE / LOW / NONE / MIXED) and never turned into a probability. There
is no `min_band` threshold: neither clause has one.

## 3. Consensus

`read_statement` runs one `gl.vm.run_nondet_unsafe`. The leader fetches the page (fetch mode fixed per source:
`get` through the contract's own HTML-to-text, or `render`), asks its model for one JSON reading and runs the code
checks. Each validator: re-checks the leader's result shape; fetches the page itself; runs the code checks on the
**leader's answer** against its own copy (no model), which must give exactly the leader's canonical reading (an
invented quote fails here); then reads the page with its own model and accepts only if its own canonical reading is
identical. Canonical reading: `(government, verdict, state, match, likelihood term, confidence, stated_as, retracts,
statement day, document type, withdrawn party, withdrawn date)`. **Steward review, 17 December 2026**: the verdict used to be compared by
class (STATE and STATE_DIRECTED one class, amendment 1), so a validator reading STATE_DIRECTED accepted a leader's STATE
and the record could name the wrong party (ATTRIBUTED_TO_STATE instead of ..._STATE_DIRECTED_GROUP). Every field the
record stores is now compared with the validator's own reading: the full verdict, the document type and what a
withdrawal withdraws. The only fields that are the leader's alone are listed by `get_rules` (`leader_only_fields`): the
leader's explanation text, its page hash, a refusal's code and detail, and the code reason of an UNSETTLED correction;
none of them reaches a status. Any refusal
agrees with any refusal (asymmetric: recording needs exact agreement, not recording needs only agreement that nothing
should be recorded). The leader's answer is capped in size (validators reject an oversized one).

The registry is read from storage once per call and passed on (amendment 2): on Studio a second read of a long string
field in the same call returned corrupted text.

## 4. State

* `registry` (JSON, frozen in the constructor) and `registry_sha256`.
* `incidents`: id to `{config, creator, created_at, config_sha256}`; frozen. Config: name, names (1-8, generic names
  refused), first_seen, location_states (registered governments), description (at most 240 characters, no braces,
  angle brackets or "="). The names and description must describe the incident, not instruct the reader: the same
  tripwire as for pages plus a list of instruction words ("answer", "treat", "classify", "set retracts"...) refuses
  obvious instructions (amendment 3) and, since amendment 4, the answer's own field names and values ("retracts",
  "no_attribution", "state_directed") and declarative rules ("count as", "pages naming", "any withdrawal"); names may not
  contain braces, angle brackets or "=". A paraphrase can still get through, so the fence (the prompt fences the text
  like page text, with a tag the creator cannot forge) and the code checks are the defence, and consumers must pin the
  creator.
* `statements` (append-only), `by_gov` (incident|government to statement list), `inc_govs`, `reads` (every read,
  with refusal code; refusals beyond 20 per incident per hour are counted, not stored).
* Spam bounds (amendment 3): at most 50 statements per incident per government, checked after the reading, and a
  withdrawal is recorded whatever the count (N_CAP), so a full record can never block a withdrawal. One address may be
  read again for an incident after 30 minutes; common variants of one address (case, a trailing slash,
  percent-encoded ordinary characters such as %6C for "l") share one cooldown key; others (an encoded space or "?", an
  extra path segment the server ignores) do not, but the same reading from any address is still refused as a duplicate. 20 incidents per account on a shared desk, 500
  incidents per desk. A reading identical to one already recorded from the same government, at any address, is not
  stored again (N_DUPLICATE).
* No admin after deployment, no funds.

## 5. The fold and the views

`position(statements, as_of, issued_by)` gives one government's position on one incident from the statements recorded
by UTC minute `as_of` (0 = all) and dated on or before day `issued_by` (0 = no limit), applied day by day in the order
they were **issued**, whatever the order in which they were read (amendment 4): an
attribution (STATE, STATE_DIRECTED, CRIMINAL) replaces the position; DECLINES sets it only when there is no
attribution yet, or when it retracts an attribution (WITHDRAWN); a later "we decline" without a retraction leaves an
attribution standing and is counted in `later_declines_ignored`. **Steward review, 16 December 2026**: once an attribution has been
made (contested or not), a withdrawal gives WITHDRAWN; a further withdrawal keeps WITHDRAWN (the newest one is
reported), and so does a later plain "we decline" (counted in `later_declines_ignored`); only a new attribution
replaces it. Before, the second of two withdrawals turned WITHDRAWN into DECLINED. Two independent checks after the
fix added: a withdrawal after a contested day and a plain decline is still WITHDRAWN; a day is CONTESTED only when its
statements, each applied alone, would leave different positions, so a page that repeats the attribution in force beside
a "we decline" of the same day keeps it (with nothing in force, an attribution and a decline of one day stay
contested); a correction (an attribution with `retracts`) applies after the other statements of its day and before
withdrawals; `later_declines_ignored` counts statements, not days; and the views' `match` is NAMED while any
statement of the attribution in force names the incident, so an agreeing page that only describes it, read later or
first, never un-names it (this changed the example cover's decision in those cases). Within one day, statements that are not withdrawals
apply first and withdrawals last, so a withdrawal beats an attribution of the same date whichever was recorded first.
If one day's statements that are not withdrawals disagree on who is blamed (verdict class or state), for example one
page read two ways or two pages that contradict each other, the day is **CONTESTED**: no attribution is in force from
it, the status says CONTESTED with no attributed state, and `contested_dates` lists the days. A later day's statement
settles it; a withdrawal on or after that day gives WITHDRAWN. Same-day statements that agree on who is blamed but
differ in detail (likelihood words, for example) are not contested; the one recorded last is reported. Because the
result does not depend on the order of reading, refusing an identical re-read (N_DUPLICATE) can never change a
position. This replaces the amendment 3 behaviour, in which a same-day withdrawal recorded first could be overtaken and
the reading recorded last of a page read two ways became the position. Fail-safe choice: a contested page cancels, it
never decides.

**Steward simulation, 18 December 2026.** Before the 17 December fix was filed again, an independent reviewer was given
every past steward rejection and attacked the fold. The rules it led to:

* *One party, two wordings.* On one day, an attribution to a state and one to a group directed by that same state blame
  one party: the day is not contested, and the more specific STATE_DIRECTED statement is reported (a press release and
  an advisory of the same day). Different states, or a state and criminals, still contest the day.
* *A withdrawal withdraws the party it names.* (Replaced by the second simulation below: the first version took every
  state named anywhere in the sentence as withdrawn.)
* *A later "we decline" contests an attribution in force.* A government that, on a later day, says it will not
  attribute the incident (for example a final assessment that names no state) now makes that day CONTESTED instead of
  leaving the attribution in force. After a withdrawal a plain decline still keeps WITHDRAWN.
* *A correction code cannot scope is UNSETTLED.* A correction that is itself hedged used to be refused, which left the
  old party on record. Code now records it as UNSETTLED: its day is CONTESTED, nobody is named from it, and it counts
  as an attribution for a later withdrawal. A later attribution settles it. (Since the second simulation a clear
  "not X but Y" correction asserts Y; see below.)
* *Code backstops.* Q_HEDGED also refuses a sentence with a denying verb anywhere, a condition ("if", "unless",
  "whether"), or a negation followed within seven words by an attributing word ("responsible", "behind", "carried out")
  and the named state; Q_SPEAKER refuses reported speech that names another registered government ("Ostmark said
  that ..."). Text struck through by CSS is dropped like `<del>`. The statement date of an updated page is the date of
  the update when the reading reports the update.

**Steward simulation 2, 18 December 2026.** A second, fresh reviewer attacked the result of the first round. The fold
itself held (every sequence of up to three statements in every reading order, and 30,000 longer ones), but the rules
feeding it let ordinary statements leave a withdrawn attribution in force, or erase a newer one. The rules now:

* *The readers say what a withdrawal withdraws.* Two answer fields, `withdrawn_party` (a state's code, CRIMINAL, or "")
  and `withdrawn_date` (the date of the statement it withdraws, or ""), compared by validators. Code keeps the party
  only if the withdrawal's own sentence names it (a name that lies inside a longer name of another registry entry, such
  as "Foreign Office" inside "Federal Foreign Office", does not count) and the date only if the sentence writes it and
  it is before the withdrawal. What the sentence does not bear out is dropped, never refused: a refused withdrawal
  would leave the attribution in force. A co-signer, a place or a state ruled out is not a withdrawn party.
* *A withdrawal takes out only what it names.* A named party, or the parties of the government's statements on the
  named date, are taken out of the attributions in force: what is left stays in force (one party) or is CONTESTED
  (several), nothing left gives WITHDRAWN, and a party not in force changes nothing (`later_declines_ignored`). So a
  withdrawal of the 12 November statement leaves a 20 November attribution to another state in force, and a named
  withdrawal after a contested day leaves the other party. A withdrawal that names neither gives WITHDRAWN, unless the
  government has blamed, since its last withdrawal or correction, a party other than the one now in force: then which
  one it withdraws cannot be told and the position is CONTESTED.
* *Withdrawals and corrections are never refused for others' words.* The reported-speech rule does not apply to them; a
  government named with the speaker ("Calder and Ostmark said", "together with Ostmark") is a co-speaker, not reported
  speech; "partner states", "media reports" are nouns.
* *"Not X but Y" asserts Y.* When a negated or withdrawn part of a sentence ("was not carried out by X", "no longer
  attributes it to X") is followed by a contrast ("but", "and now", "instead") whose part names the party recorded,
  the negated part is left out before the hedge checks; "not by the bureau itself but by a group working for it" is a
  STATE_DIRECTED attribution to that state. A negated part that names the recorded party is never left out. An
  accused's own denial ("Kestria, which denies any involvement, was responsible"), "evidence provided by" and "if
  necessary" no longer hedge the sentence.
* *Backstops.* "nothing to suggest", "too early to", "speculation", "would attribute ... once", a withdrawal phrase in an
  attribution sentence, words set off by commas right after a negation ("cannot, after a careful review of ...,
  attribute"), and a negated CRIMINAL attribution are refused; struck text is dropped in every `text-decoration` form and
  through `#id` and `tag.class` rules. A technical advisory that only says it makes no attribution is NO_ATTRIBUTION
  (refused), not a decline.
* *The example cover.* A CONTESTED location state is pending under the 2021 profile with its own reason
  (`PENDING_CONTESTED`): its statements disagree, it has not been silent.

Views: `attribution_status(incident, state, as_of)` (reported speech: status, attributed state, match, likelihood
term/band/scale, confidence, stated_as, statement date, days after first seen, URL, whether the state is a location
state), `attribution_statuses(incident, as_of)` (every location state, and every other government that spoke),
`attribution_status_issued(incident, state, day)` and `attribution_statuses_issued(incident, day)` (amendment 3: by
the date on the statements, whenever they were recorded: "what had the government said by the date of loss"; `as_of`
counts from when a statement was recorded on the desk),
`timeline`, `get_incident`, `get_registry`, `get_reads`, `check_preview` (the code checks on a given text and answer,
without web or model), `get_rules` (tables, codes, agreement rule), `totals`.

## 6. Refusal codes

M_NOT_ABOUT, M_NO_ATTRIBUTION, M_UNCLEAR (model); S_SHAPE, S_STATE (schema); Q_NOT_ON_PAGE, Q_SPEAKER, Q_DATE,
Q_INCIDENT, Q_STATE (quote); W_BEFORE_INCIDENT, W_FUTURE (window); F_FETCH, F_EMPTY, F_TOO_LONG (fetch);
Q_HEDGED (quote: the sentence does not assert the attribution); I_INJECTION; N_DUPLICATE, N_CAP (record).

## 7. Consumer

`contracts/examples/cyber_cover.py` (ParametricCyberCover) pins the desk's registry hash and the incident's creator and
config hash, lists the location states the insured's computers sit in, and picks a profile. It never decides cover; its
outcomes are PAUSED or NOT_PAUSED, with a reason.

* 2023 wording (default): PAUSED (`STATE_ATTRIBUTION_ON_RECORD`) while a location state's government attributes the
  incident to a state or a state-directed group; otherwise NOT_PAUSED (`NO_STATE_ATTRIBUTION_ON_RECORD`): the
  exclusion is not triggered by this record, and the insurer may still prove it on other evidence. The pause is this
  example's design choice; the A wording itself has no pause.
* 2021 wording (optional, withdrawn by the LMA in Jan 2023): PAUSED on such an attribution (`PRIMARY_FACTOR`), PAUSED
  while every location state is silent within `reasonable_days` of first seen (`PENDING`; the number is the example's,
  30 by default; the clause says only "an unreasonable length of time"), otherwise NOT_PAUSED (`INSURER_MUST_PROVE`).
  The 2021 profile pauses during the pending period without checking whether the insurer relies on a reasonable
  inference. With several location states, one that declines or names criminals ends the wait even while another is
  still within its reasonable time. A withdrawal ends the 2021 pending period like a refusal to attribute, even if the
  government says its investigation continues; a consumer that reads that as "pending again" should treat WITHDRAWN as
  silent. A CONTESTED location state (amendment 4) puts no attribution in force: under the 2023 profile the cover is
  not paused by it (the words say its statements disagree), and under the 2021 profile it is pending within the
  reasonable time with its own reason, `PENDING_CONTESTED` (steward simulation 2: it has spoken, so it is not called
  silent).
* `accept_described` chooses whether an attribution that identifies the incident without naming it counts.
* Bookkeeping only; no money moves. The change log keeps the first 500 changes and then stops logging (stated in the
  result).

## 8. Threat model (short)

* A lying leader (wrong field, invented quote) is rejected by validators; tests cover each field.
* A lookalike government site is refused by code before any fetch (exact host, path prefix ending in /).
* A government page that only reports another government's words, or a statement by the attacking state on the
  victim's site, is refused (speaker check).
* Hidden or struck-through text is dropped before reading; text addressed to AI readers trips a refusal.
* The incident creator's names and description are checked for obvious instructions and fenced in the prompt
  (amendment 3); declarative phrasing can get past the word check, so the fence and the code checks are the defence.
* Common variants of one address share one cooldown; others (an encoded space or "?", an extra path segment the server
  ignores) do not, but the same reading from any address is still refused as a duplicate (amendment 3).
* Re-reads of one statement cannot lock in a reading: a page read two ways makes its day CONTESTED (no attribution in
  force), and a same-day withdrawal beats the attribution whichever was read first (amendment 4, section 5). A wrong
  reading agreed by the validators can cancel a right one; it cannot replace it.
* An old statement (before the incident) is refused; an older statement read after a newer one never overrides it.
* Incident ids are first come, first served: consumers pin creator and config hash. The registry is the deployer's
  choice: consumers pin its hash, and anyone may deploy a desk with their own registry.
* **Redirects.** GenVM follows redirects (up to 10, to any public host) and the contract cannot see the final address,
  so an official prefix that redirects elsewhere, or contains an open redirect, is read as official. Registry deployers
  should list only prefixes without redirectors. Render-mode sources follow script and meta redirects too.
* **Hidden text.** Hidden and struck-through text is dropped only for `get` sources (the contract's own HTML-to-text).
  `render` sources use the browser's own text, so off-screen or struck-through text may reach the readers.
* Not covered: a compromised official website, or a government changing a page after it was read (the desk keeps
  the leader's page hash and quotes, not the page).
