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


def fresh_table(score_a="eval/records/live-fresh-f1-score-class-A.json", score_b="eval/records/live-fresh-f1-score-class-B.json"):
    """The fresh held-out set: labels A and B side by side, what the contract recorded, and the outcome against each."""
    A, B = (json.loads((ROOT / p).read_text()) for p in (score_a, score_b))
    items = {i["id"]: i for i in json.loads((ROOT / "eval/fresh/set.json").read_text())["items"]}
    incs = json.loads((ROOT / "eval/fresh/incidents.json").read_text())
    reg = json.loads((ROOT / "eval/fresh/registry.json").read_text())
    govs = {k: v["name"] for k, v in reg["governments"].items()}
    states = {k: v["name"] for k, v in reg["states"].items()}
    word = {"CORRECT": "as labelled", "FIELD_DIFF": "detail differs", "MISSED": "missed", "WRONG_RECORD": "wrong"}
    lines = ["| Item | Government (fetch) | Incident | Label A | Label B | Got | vs A | vs B |", "|---|---|---|---|---|---|---|---|"]
    bi = {x["id"]: x for x in B["items"]}
    for x in A["items"]:
        y, m = bi[x["id"]], items[x["id"]]
        g = x["got"]
        got = desc(g, states) if g.get("decision") == "RECORD" else ("no agreement" if g.get("status") == "UNDETERMINED" else f"no record ({g.get('code') or g.get('status')})")
        oa = word[x["outcome"]] + (f" ({', '.join(x['differs'])})" if x["differs"] and x["outcome"] != "MISSED" else "")
        ob = word[y["outcome"]] + (f" ({', '.join(y['differs'])})" if y["differs"] and y["outcome"] != "MISSED" else "")
        pair = " (paired with a different incident)" if m.get("pair") else ""
        lines.append(f"| {x['id']} | {govs[m['gov']]} ({m['fetch']}) | {incs[m['incident']]['name']}{pair} | {desc(x['expected'], states)} | "
                     f"{desc(y['expected'], states)} | {got} | {oa} | {ob} |")
    return "\n".join(lines)


if __name__ == "__main__":
    if sys.argv[1:2] == ["fresh"]:
        print(fresh_table(*sys.argv[2:]))
    else:
        print(table(*sys.argv[1:]))
