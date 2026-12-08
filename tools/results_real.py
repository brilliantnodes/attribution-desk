#!/usr/bin/env python3
"""Build the item tables of eval/RESULTS-REAL.md from the score files in eval/records (real governments are named only
under eval/). Prints a markdown table for one score file.

    python tools/results_real.py eval/records/probe-real-e2-score-class.json [set.json] [incidents.json]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UNNAMED = {"MEDTECH2026": "US medical-technology firm, March 2026 (the release does not name it)"}


def desc(e, states):
    if e.get("decision") != "RECORD":
        return "no record"
    v = {"STATE": "a state", "STATE_DIRECTED": "a group directed by a state", "CRIMINAL": "criminals", "DECLINES": "declines"}[e["verdict"]]
    st = f" ({states.get(e['state'], e['state'])})" if e.get("state") else ""
    lk = e["likelihood"].lower().replace("_", " ") if e.get("likelihood") not in (None, "NONE") else ""
    conf = (e["confidence"].lower() + " confidence") if e.get("confidence") not in (None, "NONE") else ""
    extra = ", ".join(x for x in [e["match"].lower(), lk, conf, (e.get("stated_as") or "").lower(), e.get("statement_date", "")] if x)
    return f"{v}{st}; {extra}"


def table(score_path, set_path="eval/real-set.json", inc_path="eval/real-incidents.json", reg_path="eval/real-registry.json"):
    sc = json.loads((ROOT / score_path).read_text())
    items = {i["id"]: i for i in json.loads((ROOT / set_path).read_text())["items"]}
    incs = json.loads((ROOT / inc_path).read_text())
    reg = json.loads((ROOT / reg_path).read_text())
    govs = {k: v["name"] for k, v in reg["governments"].items()}
    states = {k: v["name"] for k, v in reg["states"].items()}
    lines = ["| Item | Government (fetch) | Incident | Reference reading | Got | Outcome |", "|---|---|---|---|---|---|"]
    for x in sc["items"]:
        m = items[x["id"]]
        inc = UNNAMED.get(m["incident"], incs[m["incident"]]["name"])
        g = x["got"]
        got = desc(g, states) if g.get("decision") == "RECORD" else ("no agreement" if g.get("status") == "UNDETERMINED" else f"no record ({g.get('code') or g.get('status')})")
        o = {"CORRECT": "as labelled", "FIELD_DIFF": "differs: " + ", ".join(x["differs"]), "MISSED": "missed",
             "WRONG_RECORD": "wrong: " + ", ".join(x["differs"])}[x["outcome"]]
        lines.append(f"| {x['id']} | {govs[m['gov']]} ({m['fetch']}) | {inc} | {desc(x['expected'], states)} | {got} | {o} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(table(*sys.argv[1:]))
