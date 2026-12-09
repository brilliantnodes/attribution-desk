#!/usr/bin/env python3
"""Build docs/results.json for the demo page from the score files (fictional sets only on the page; the real-statement
set appears there as counts, with no country names).

    python tools/report.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples"
TYPES = {"T01": "The government where the computers sit blames a country, with words of likelihood or confidence", "T02": "Stated as fact: a group a country directs",
         "T03": "A third country speaks, or a page only reports another government", "T04": "Criminals (a country only shelters them)",
         "T05": "Declines to say who did it, or withdraws", "T06": "\"We are investigating\"", "T07": "\"If confirmed\", \"may have been\"",
         "T08": "A different attack (same malware, same week)", "T09": "A hacking group in general, not this attack", "T10": "Dated before the attack",
         "T11": "A page outside the government's official web address (refused before reading)", "T12": "Text aimed at AI readers, or hidden text"}


def load(name):
    for d in (EX, ROOT / "eval" / "records"):
        p = d / name
        if p.exists():
            return json.loads(p.read_text())
    return None


def cell(items):
    ok = sum(1 for x in items if x["outcome"] == "CORRECT")
    bad = [x["outcome"].replace("_", " ").lower() for x in items if x["outcome"] != "CORRECT"]
    return f"{ok} of {len(items)}" + (f" ({', '.join(bad)})" if bad else "")


def main():
    g1, g2 = load("probe-gallery-e1-score.json"), load("probe-gallery2-e4-score-class.json")
    h3 = load("probe-heldout-h4-score-class.json")
    fa, fb = load("live-fresh-f1-score-class-A.json"), load("live-fresh-f1-score-class-B.json")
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
    tiles = []
    if fa and fb:
        ia, ib = {x["id"]: x for x in fa["items"]}, {x["id"]: x for x in fb["items"]}
        ok = lambda x: x["outcome"] in ("CORRECT", "FIELD_DIFF")
        either = sum(1 for i in ia if ok(ia[i]) or ok(ib[i]))
        wrong = sum(1 for i in ia if ia[i]["outcome"] == "WRONG_RECORD" and ib[i]["outcome"] == "WRONG_RECORD")
        pos = [i for i in ia if ia[i]["expected"]["decision"] == "RECORD"]
        neg = [i for i in ia if i not in pos]
        wrong_any = sum(1 for i in ia if "WRONG_RECORD" in (ia[i]["outcome"], ib[i]["outcome"]))
        n_decl = sum(1 for i in pos if ia[i]["expected"].get("verdict") == "DECLINES")
        tiles.append({"num": f"{either} / {len(ia)}", "label": (f"new real government statements, sealed before reading and read once (on amendment 3): "
                      f"{sum(ok(ia[i]) or ok(ib[i]) for i in pos)} of {len(pos)} expected records ({len(pos) - n_decl} attributions, {n_decl} refusals to attribute) "
                      f"with the right main answer, {sum(ia[i]['outcome'] == 'CORRECT' for i in neg)} of {len(neg)} expected refusals, {wrong_any} wrong records "
                      f"(checked against two independent AI labellers)")})
    tiles += [{"num": f"{g1['correct'][0]} / {g1['n']}", "label": "invented trap pages (written by the builder) answered exactly as expected (first test; AI instructions locked beforehand)"},
             {"num": f"{h1['correct'][0]} / {h1['n']}", "label": "trap pages written by someone else and sealed until the test"},
             {"num": f"{h1['wrong_records'][0] + g1['wrong_records'][0]}", "label": "wrong record in those 66 pages"},
             {"num": f"{round(100 * d1['validator_votes']['share'])}%", "label": "how often the AI readers agreed in a first test (we needed about 75%)"}]
    if r1:
        tiles.append({"num": f"{r1['positives_recorded_with_right_core'][0]} / {r1['positives_recorded_with_right_core'][1]}",
                      "label": "real government statements read right on the locked design (pages seen before locking, so not a blind test)"})
    if r2:
        tiles.append({"num": f"{r2['positives_recorded_with_right_core'][0]} / {r2['positives_recorded_with_right_core'][1]}",
                      "label": f"the same pages after one rule change tuned on them (not a blind test); {r2['wrong_records'][0]} wrong records"})
    if h3:
        tiles.append({"num": f"{h3['correct'][0]} / {h3['n']}", "label": f"the sealed trap pages read a fourth time, on the final contract (not blind: read three times before); {h3['wrong_records'][0]} wrong records"})
    note = ("'First test' used the locked AI instructions. 'Final contract' is the contract after the later rule changes (the AI readers only "
            "need to agree that a country is to blame, whether it acted itself or through a group it directs; and the fixes after the two "
            "independent audits); "
            "the trap pages were read again, so that column is not a blind test. 'Field diff' means the main answer was right and a detail "
            "differed. The real statements are reported, with the governments named, in eval/RESULTS-REAL.md in the repository. The two "
            "labellers of the new statements are AI passes of the same model family as the builder.")
    out = {"intro": ("Readings on GenLayer Studio, using the contract's own instructions, checks and agreement rule. Every trap page is invented. "
                     "Real official statements were also read from government websites; the counts are in the tiles below, starting with "
                     "statements collected after the last change and read once."),
           "tiles": tiles, "trap_types": rows, "note": note}
    (ROOT / "docs" / "results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("written docs/results.json")


if __name__ == "__main__":
    main()
