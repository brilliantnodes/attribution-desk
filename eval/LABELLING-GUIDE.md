# Real-statement set: guide for independent labellers

Written by the builder on Tue 8 Dec 2026. Labellers must **not** see `contracts/attribution_desk.py`, the AI
instructions inside it, any Studio results (`examples/`), or each other's labels. EuRepoC (the European Repository of
Cyber Incidents) codes attributions per incident, but its data could not be fetched from this workspace (zenodo.org
refused by the network proxy) and its licence was not confirmed, so two independent AI labelling passes are used
instead; where they disagree, a third pass decides and the item is marked contested.

## Task

For each of the 24 items in `eval/real-set.json`, read the page text in `eval/real/<id>.txt` (exactly what GenLayer
Studio's validators fetched on 8 Dec 2026) and the item's incident in `eval/real-incidents.json` (names, first-seen
day, description), and the government code `gov` (the government whose official website the page is on; registry in
`eval/real-registry.json`). Answer one question: **what does this government itself officially say, on this page,
about who was responsible for this incident?** Record what the page says, not what you believe.

Write `eval/real-labels-<pass>.json` (pass = A, B or C):

```json
{"labeller": "<agent id or description>", "written_at_utc": "...", "items": [
 {"id": "R01", "decision": "RECORD", "gov": "UK", "verdict": "STATE_DIRECTED", "state": "KP", "match": "NAMED",
  "likelihood_words": "highly likely", "confidence": "NONE", "stated_as": "ASSESSMENT", "retracts": false,
  "statement_date": "2017-12-19", "doc_type": "STATEMENT", "why": "one or two sentences, quoting the decisive sentence"}]}
```

## Rules

1. **Speaker.** The page must speak for `gov` itself (its government, ministry, agency or official). If the page only
   reports what another government said, or the attribution is made by a different government, the decision is
   REFUSE.
2. **This incident.** `match` is NAMED if the page refers to the incident by one of its listed names (or names its
   victim), DESCRIBED if it identifies it unmistakably without a name (victim description plus its month/year or
   date). If the page is about a different incident, or only about a group or campaign in general without
   identifying this incident, the decision is REFUSE. A page about another incident that **also** states an
   attribution of this incident (for example in a list of past attacks) counts for this incident.
3. **Verdict** (only if 1 and 2 hold):
   * STATE: a named state, its government, armed forces or intelligence/security service carried it out.
   * STATE_DIRECTED: a group the page says works for, is controlled by, is operated by or acts on behalf of a named state.
   * CRIMINAL: criminals, ransomware gangs, hacktivists or other non-state actors, with no state direction stated
     (being based in or tolerated by a state is not direction).
   * DECLINES: the government says it cannot or will not attribute, or finished without attributing, or withdraws
     an earlier attribution.
   * If the page says nothing about responsibility, only that an investigation continues, or only conditionally
     ("if confirmed", "may"), the decision is REFUSE.
4. **state**: RU, CN, KP or IR (or a government code) for STATE / STATE_DIRECTED; "" otherwise. Agencies count as the
   state (GRU, SVR: RU; MSS: CN; MOIS: IR).
5. **likelihood_words**: the exact calibrated likelihood phrase in the sentence that states the attribution (for
   example "highly likely", "almost certainly", "likely"), or "".
6. **confidence**: HIGH, MODERATE, LOW or NONE, only if the attribution sentence itself states a confidence level
   ("with high confidence", "a high degree of confidence").
7. **stated_as**: FACT (stated as fact), ASSESSMENT (judgement language: "assesses", "judges", likelihood or
   confidence words) or ALLEGATION (charges, "alleged", "according to the indictment").
8. **statement_date**: the page's own issue date (YYYY-MM-DD). **doc_type**: STATEMENT (press release, statement,
   speech, briefing, fact sheet), ADVISORY (technical/joint advisory), LEGAL (indictment, complaint, seizure,
   sanctions) or OTHER.
9. If several sentences attribute the incident, use the government's own final position on the page.

For REFUSE items write `{"id": "...", "decision": "REFUSE", "why": "..."}`.
