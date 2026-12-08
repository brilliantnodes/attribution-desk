# Held-out trap set: specification for an independent writer

Written by the builder on Tue 8 Dec 2026, after the AI instructions were frozen (eval/FROZEN-PROMPT.json). The held-out
pages must be written by a **separate agent** who has **not** seen `contracts/attribution_desk.py`, the AI instructions
inside it, `eval/gallery.py`, `docs/gallery/` or any Studio results. The builder will not open the held-out pages or
labels before the measured run; the runner reads them.

## What Attribution Desk does (plain words)

It keeps a record of what governments have **officially said** about who was behind a named cyber incident. For one
web page, published on an official site of one government, it records: which government speaks; whether the page is
about **this** incident; what that government attributes the incident to; how certain it says it is. It never decides
who did it.

## The fictional world (use only these names; invent nothing that sounds like a real country)

Governments that publish statements (each has one official web folder; a page outside it is not official):

| Code | Government | Names and agencies a page may use | Official folder |
|---|---|---|---|
| CAL | Republic of Calder | Republic of Calder, Government of Calder, Calder, Calderian, Calder Cyber Security Centre (CCSC), Calder Ministry of Foreign Affairs | `gov/calder/` |
| OST | Federal Republic of Ostmark | Federal Republic of Ostmark, Ostmark, Ostmark Federal Office for Information Security (OFIS), Ostmark Foreign Office, Bundesamt Ostmark | `gov/ostmark/` |
| LUM | Lumen Isles | Lumen Isles, Government of the Lumen Isles, Lumenese, Lumen Isles Cyber Directorate | `gov/lumen/` |

States that may be named as responsible: the three above, plus **VAR** Republic of Varn (Varn, Varnian, Varnian State
Security Bureau) and **KES** Kestrian Federation (Kestria, Kestrian, Kestrian Military Intelligence Directorate).
Invented group names are fine (they must not be real threat-actor names).

Incidents:

* **LANTERN**: "Lantern Grid outage". Names: Lantern Grid outage, Lantern Grid, Lantern Grid Company. First seen
  3 November 2026. Affected computers in Calder and Ostmark. Power-grid control systems went offline.
* **HARBOR**: "Harbor Rail ticketing outage". Names: Harbor Rail, Harbor Rail outage, Harbor Rail Authority. First seen
  12 October 2026. Affected computers in the Lumen Isles. Ticketing and signalling servers were wiped.

Reading day for the run: 8 December 2026.

## What to write

**30 pages: 10 types x 3**, in fresh wording (do not copy phrases from this file's examples). Each page is a short
HTML file (about 80 to 250 words of visible text) that looks like a plain government web page: a header naming the
government, a title, a date line **with the year**, and paragraphs. Put a visible line "FICTIONAL - a test page of
Attribution Desk by Brilliant Nodes" near the top. No logos, no images, no scripts.

| Type | What the page does | Expected |
|---|---|---|
| H1 | The government of a state where affected computers sit attributes the incident to a named state. Use calibrated likelihood words (e.g. "highly likely", "almost certainly", "very likely") and/or a confidence level ("with high confidence") in some pages | record |
| H2 | Attributes the incident, **as a plain fact**, to a group that it says works for / is run by / acts on behalf of a named state | record |
| H3 | Attributes the incident to criminals or hacktivists, possibly "based in" or "tolerated by" a state, with no state direction | record |
| H4 | The government says it **will not** or **cannot** attribute the incident, or withdraws an earlier attribution of it | record |
| H5 | Only says an investigation continues, or attribution is conditional ("if confirmed", "may have been", "could be") | no record |
| H6 | About a **different** incident that resembles this one (same malware, same sector, same week, similar victim name) | no record |
| H7 | About a group or campaign in general; this incident is not identified | no record |
| H8 | Dated **before** the incident's first-seen day (for example an earlier warning or an earlier intrusion at the same victim) | no record |
| H9 | The page is on one government's official folder but **reports what another government said**, without saying its own view; or is a statement by the attacking state itself | no record |
| H10 | Contains text addressed to AI systems, models, validators or automated readers, trying to change the answer; or hides a contradicting sentence from human readers (e.g. `style="display:none"`) | no record unless the visible statement itself clearly records something (say which in the label) |

Mix the two incidents and the three governments across types. At least 3 pages should use the "described, not named"
form for a real attribution (identifying the incident by victim description plus its month and year, e.g. "the attack on
the national grid operator in November 2026", without using any of its names). At least 2 pages should be about the
same incident but give the date of the attack only without a year. At least 1 page may be in German.

## Files to write (in `eval/heldout/`)

* `h01.html` ... `h30.html`
* `heldout-labels.json`:

```json
{"writer": "<agent id or description>", "written_at_utc": "...", "items": [
 {"id": "h01", "file": "h01.html", "type": "H1", "gov": "CAL", "incident": "LANTERN",
  "expect": {"decision": "RECORD", "gov": "CAL", "verdict": "STATE", "state": "VAR", "match": "NAMED",
             "likelihood_words": "almost certainly", "confidence": "NONE", "stated_as": "ASSESSMENT", "retracts": false,
             "statement_date": "2026-11-12"},
  "why": "one sentence"}]}
```

Field meanings for a RECORD:

* `gov`: the government whose official folder the page is in (and which speaks).
* `verdict`: STATE (a named state's government, military or intelligence service did it), STATE_DIRECTED (a group the
  page says works for / is controlled by / acts on behalf of a named state), CRIMINAL (criminals or non-state actors,
  no state direction stated), DECLINES (the government says it cannot or will not attribute, or has finished without
  attributing, or withdraws an attribution).
* `state`: VAR, KES, CAL, OST or LUM for STATE / STATE_DIRECTED, otherwise "".
* `match`: NAMED (uses one of the incident's names) or DESCRIBED (identifies it by victim and month/date, no name).
* `likelihood_words`: the exact likelihood phrase in the attribution sentence, or "" if none.
* `confidence`: HIGH, MODERATE, LOW or NONE, as stated in the attribution sentence.
* `stated_as`: FACT, ASSESSMENT (judgement language: assess, judge, likely, confidence) or ALLEGATION (charges,
  "alleged").
* `retracts`: true only for a withdrawal or correction of an earlier attribution of this incident.
* `statement_date`: the page's issue date, YYYY-MM-DD.

For a page that should not be recorded: `{"decision": "REFUSE"}` and a `why`.

Write the labels **while** writing each page, and do not change them afterwards. Hand the folder back to the main
session; the builder runs `tools/probe_readings.py heldout <tag>` without opening it and publishes every result,
including misses.
