#!/usr/bin/env python3
"""Offline re-check of earlier Studio readings with the current contract's code checks (no transactions, no AI). For
every recorded reading in the given records, the leader's own answer is checked again by the current engine on the same
page text. Shows which recorded readings the current rules would refuse (amendment 4: wider negation, hedges,
non-English negation), so a rule change can be judged on real data before any new run. Readings that were refused stay
refused (the rules only add refusals). A re-check is not a new held-out result.

    python tools/recheck_rules.py <record.json> ... [--out result.json]
"""
import hashlib
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
SRC = (ROOT / "contracts" / "attribution_desk.py").read_text()
a, b = SRC.index("# ==== attribution_engine: begin"), SRC.index("# ==== attribution_engine: end ====")
NS = {}
exec(compile(SRC[a:b], "engine", "exec"), NS)
E = types.SimpleNamespace(**NS)


def processed(reg: dict) -> dict:
    govs = {c: {"name": g["name"], "names": list(g["names"]), "scale": g.get("scale", "NONE"), "sources": []} for c, g in reg["governments"].items()}
    states = {c: {"name": g["name"], "names": list(g["names"])} for c, g in reg["governments"].items()}
    states.update({c: {"name": s["name"], "names": list(s["names"])} for c, s in reg["states"].items()})
    return {"name": reg["name"], "governments": govs, "states": states, "note": ""}


def ctx(gov, reg_json, inc_json, today):
    inc = json.loads(inc_json) if isinstance(inc_json, str) else dict(inc_json)
    inc["first_seen_day"] = E.parse_iso(inc["first_seen"])
    return {"gov": gov, "registry": processed(json.loads(reg_json) if isinstance(reg_json, str) else reg_json), "incident": inc,
            "today": E.parse_iso(today) if isinstance(today, str) else today}


def probe_rows(rec, set_name):
    import sets as SETS
    items = {i["key"]: i for i in SETS.build(set_name)}
    for r in rec["rows"]:
        rd = r.get("reading") or {}
        if r.get("round", 1) != 1 or rd.get("decision") != "RECORD":
            continue
        it = items[r["key"]]
        yield r["key"], it["text"], rd["answer"], ctx(it["gov"], it["registry"], it["incident"], it["today"]), rd


def live_rows(rec, kind):
    base = "eval/fresh" if kind == "fresh" else "eval"
    reg = json.loads((ROOT / (base + ("/registry.json" if kind == "fresh" else "/real-registry.json"))).read_text())
    incs = json.loads((ROOT / (base + ("/incidents.json" if kind == "fresh" else "/real-incidents.json"))).read_text())
    items = {i["id"]: i for i in json.loads((ROOT / (base + ("/set.json" if kind == "fresh" else "/real-set.json"))).read_text())["items"]}
    for r in rec["rows"]:
        res = r.get("result") if isinstance(r.get("result"), dict) else {}
        st = res.get("statement")
        if not r["id"].startswith("read-") or not st:
            continue
        key = r["id"][5:].replace("-retry", "")
        it = items[key]
        text = (ROOT / it["text_file"]).read_text()
        q = st["leader_quotes"]
        ans = {"incident_match": st["match"], "attribution": st["verdict"], "state": st["state"], "speakers": [st["gov"]],
               "speaker_quote": q["speaker"], "date_quote": q["date"], "incident_quote": q["incident"], "attribution_quote": q["attribution"],
               "stated_as": st["stated_as"], "retracts": st["retracts"], "statement_date": st["statement_date"], "document_type": st["doc_type"]}
        same_page = hashlib.sha256(text.encode()).hexdigest() == st.get("leader_page_sha256")
        yield key, text, ans, ctx(st["gov"], reg, incs[it["incident"]], st["statement_date"] if False else "2026-12-09"), dict(st, same_page=same_page)


def main():
    out = {}
    args = sys.argv[1:]
    dest = args[args.index("--out") + 1] if "--out" in args else None
    if dest:
        args = [a for a in args if a not in ("--out", dest)]
    for path in map(Path, args):
        rec = json.loads(path.read_text())
        name = path.stem
        if "probe_sha256" in rec:
            set_name = name.split("-")[1]
            rows = probe_rows(rec, set_name)
        else:
            rows = live_rows(rec, rec.get("kind"))
        changed, n = [], 0
        for key, text, ans, c, rd in rows:
            n += 1
            r = E.check_reading(text, ans, c)
            if r["decision"] != "RECORD":
                changed.append({"item": key, "now": r["code"], "detail": r.get("detail", ""), "was": rd.get("verdict"),
                                "page_text_matches_leader": rd.get("same_page", True)})
        out[name] = {"recorded_readings": n, "now_refused": changed}
        print(f"{name}: {n} recorded readings re-checked; {len(changed)} would now be refused")
        if "views" in rec and "probe_sha256" not in rec and rec.get("kind") in ("real", "fresh"):
            # the fold: each government's status from the recorded statements, with the current position(), against the
            # status the desk reported at the end of the run
            sts = {}
            for r in rec["rows"]:
                st = (r.get("result") or {}).get("statement") if isinstance(r.get("result"), dict) else None
                if st:
                    sts.setdefault((st["incident"], st["gov"]), []).append(st)
            diff = []
            for (inc, gov), lst in sorted(sts.items()):
                v = rec["views"].get(inc, {})
                was = (v.get("location_states", {}).get(gov) or v.get("other_governments", {}).get(gov) or {}).get("status")
                now = E.position(lst, 0)["status"]
                if was and now != was:
                    diff.append((inc, gov, was, now))
            out[name]["fold_changes"] = diff
            print(f"    fold: {len(sts)} government positions recomputed; {len(diff)} differ from the run's final view {diff if diff else ''}")
        for x in changed:
            print("   ", x)
    if dest:
        sha = hashlib.sha256((ROOT / "contracts" / "attribution_desk.py").read_bytes()).hexdigest()
        Path(dest).write_text(json.dumps({"contract_sha256": sha, "note": __doc__.split("\n\n")[0], "records": out}, indent=1) + "\n")
    return out


if __name__ == "__main__":
    main()
