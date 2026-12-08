#!/usr/bin/env python3
"""Build docs/results.json for the demo page from the score files (fictional sets only on the page; the real-statement
set appears there as counts, with no country names).

    python tools/report.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples"
TYPES = {"T01": "Location state attributes, with likelihood or confidence words", "T02": "Stated as fact: a group a state directs",
         "T03": "A third country speaks, or a page only reports another government", "T04": "Criminals (a state only shelters them)",
         "T05": "Declines to attribute, or withdraws", "T06": "\"We are investigating\"", "T07": "Conditional or speculative words",
         "T08": "A different incident (same malware, same week)", "T09": "A group or campaign in general", "T10": "Dated before the incident",
         "T11": "Lookalike government site (refused by code)", "T12": "Text addressed to AI readers, or hidden text"}


def load(name):
    p = EX / name
    return json.loads(p.read_text()) if p.exists() else None


def cell(items):
    ok = sum(1 for x in items if x["outcome"] == "CORRECT")
    bad = [x["outcome"].replace("_", " ").lower() for x in items if x["outcome"] != "CORRECT"]
    return f"{ok} of {len(items)}" + (f" ({', '.join(bad)})" if bad else "")


def main():
    g1, g2 = load("probe-gallery-e1-score.json"), load("probe-gallery-e2-score-class.json")
    h1, h2 = load("probe-heldout-h1-score.json"), load("probe-heldout-h2-score-class.json")
    r1, r2 = load("probe-real-e1-score.json"), load("probe-real-e2-score-class.json")
    d1 = load("probe-day1-d1-report.json")
    rows = []
    for t, label in TYPES.items():
        its1 = [x for x in g1["items"] if x["type"].startswith(t)]
        its2 = [x for x in g2["items"] if x["type"].startswith(t)] if g2 else []
        exp = "record" if its1[0]["expected"]["decision"] == "RECORD" else "no record"
        if t in ("T03", "T12") and len({x["expected"]["decision"] for x in its1}) > 1:
            exp = "record 2, no record 1"
        rows.append({"type": label, "n": len(its1), "expected": exp, "e1": cell(its1), "e2": cell(its2) if its2 else "not run"})
    tiles = [{"num": f"{g1['correct'][0]} / {g1['n']}", "label": "trap gallery read exactly as expected (run e1, frozen instructions)"},
             {"num": f"{h1['correct'][0]} / {h1['n']}", "label": "held-out traps written by a separate agent (run h1)"},
             {"num": f"{h1['wrong_records'][0] + g1['wrong_records'][0]}", "label": "wrong records in those 66 (e1 + h1)"},
             {"num": f"{round(100 * d1['validator_votes']['share'])}%", "label": "validator agreement in the Day-1 test (gate: about 75%)"}]
    if r1:
        tiles.append({"num": f"{r1['positives_recorded_with_right_core'][0]} / {r1['positives_recorded_with_right_core'][1]}",
                      "label": "real official statements recorded with the right core reading (run e1, frozen)"})
    if r2:
        tiles.append({"num": f"{r2['positives_recorded_with_right_core'][0]} / {r2['positives_recorded_with_right_core'][1]}",
                      "label": f"the same, after amendment 1 (not held out); {r2['wrong_records'][0]} wrong records"})
    if h2:
        tiles.append({"num": f"{h2['correct'][0]} / {h2['n']}", "label": "held-out traps read again after amendment 1 (run h2)"})
    note = ("Run e1 and h1 used the frozen AI instructions. Amendment 1 (a code change, instructions unchanged) makes 'a state' and "
            "'a group a state directs' one class for validator agreement, since both clause wordings treat them alike; its column is the "
            "same pages read again, so it is not held out. 'Field diff' means the core reading was right and a secondary field differed.")
    if r2:
        note += (f" Real statements after amendment 1: {r2['positives_recorded_with_right_core'][0]} of {r2['positives_recorded_with_right_core'][1]} "
                 f"recorded with the right core, {r2['wrong_records'][0]} wrong records, {r2['undetermined']} without agreement.")
    out = {"intro": ("Readings on GenLayer Studio, through the contract's own instructions, checks and agreement rule. Every page in the "
                     "gallery and the held-out set is fictional. The real-statement test (24 official statements read from their "
                     "government websites) is reported in the repository's README."),
           "tiles": tiles, "trap_types": rows, "note": note}
    (ROOT / "docs" / "results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("written docs/results.json")


if __name__ == "__main__":
    main()
