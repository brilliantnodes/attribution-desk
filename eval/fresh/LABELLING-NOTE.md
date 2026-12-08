# Fresh held-out set: note for the labelling pass

Use [eval/LABELLING-GUIDE.md](../LABELLING-GUIDE.md) unchanged, with these files in place of the real-set files:

* items: `eval/fresh/set.json` (15 items, F01 to F15; F14 and F15 pair a statement with a different incident)
* page text: `eval/fresh/texts/<id>.txt` (exactly what GenLayer Studio's validators fetched on 8 Dec 2026)
* incidents: `eval/fresh/incidents.json`; governments and states: `eval/fresh/registry.json`
* write: `eval/fresh/labels-A.json` (a second pass, if run, writes `labels-B.json` without seeing A)

Do not open `contracts/`, `examples/`, `eval/records/` or any other labels. The pages were collected by the builder,
who also wrote the incidents and the registry entries after seeing them; the builder writes no labels for this set.
