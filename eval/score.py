#!/usr/bin/env python3
"""Score Studio readings against the pre-registered expected readings.

    python eval/score.py gallery examples/probe-gallery-<tag>.json
    python eval/score.py heldout examples/probe-heldout-<tag>.json
    python eval/score.py real    eval/records/probe-real-<tag>.json [--class]
    python eval/score.py gallery2 examples/probe-gallery2-<tag>.json [--class]
    python eval/score.py fresh   eval/records/live-fresh-<tag>.json [--class]   # against labels-A (and labels-B if present)

Outcome per item (the agreed reading of the transaction; UNDETERMINED or a stalled transaction records nothing):
  CORRECT        expected RECORD and the agreed record equals it on every scored field; or expected REFUSE and nothing recorded
  WRONG_RECORD   something was recorded that the label does not give: a record where a refusal was expected, or a record whose
                 government, verdict, state or incident match differs from the label (a wrong core)
  FIELD_DIFF     the core (government, verdict, state, match) is right but a secondary field differs (likelihood term,
                 confidence, stated-as, retraction, statement date, document type where labelled)
  MISSED         expected RECORD and nothing was recorded (refused, UNDETERMINED or stalled)
Lookalike gallery URLs are refused by the contract's code before any reading (CORRECT, computed, no transaction).
Wilson 95% intervals. Writes <record>-score.json.
"""
import json
import math
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ("gov", "verdict", "state", "match")
SECONDARY = ("likelihood", "confidence", "stated_as", "retracts", "statement_date", "doc_type")


def engine():
    src = (ROOT / "contracts" / "attribution_desk.py").read_text()
    a, b = src.index("# ==== attribution_engine: begin"), src.index("# ==== attribution_engine: end ====")
    ns = {}
    exec(compile(src[a:b], "engine", "exec"), ns)
    return types.SimpleNamespace(**ns)


E = engine()


def wilson(k: int, n: int) -> list:
    if n == 0:
        return [0.0, 0.0]
    z, p = 1.96, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 3), round(min(1.0, c + h), 3)]


def term_of(words) -> str:
    """Likelihood words as a labeller wrote them -> the code's term (NONE if empty, MIXED if several)."""
    if not words:
        return "NONE"
    t = E._phrases(E.fold(words), E.LIKELIHOOD_WORDS)
    return "NONE" if not t else (t[0] if len(set(t)) == 1 else "MIXED")


def got_of(row) -> dict:
    r = (row or {}).get("reading") or {}
    if (row or {}).get("status") not in ("ACCEPTED", "FINALIZED") or r.get("decision") != "RECORD":
        return {"decision": "NONE", "code": r.get("code", ""), "status": (row or {}).get("status")}
    return {"decision": "RECORD", "gov": r["gov"], "verdict": r["verdict"], "state": r["state"], "match": r["match"],
            "likelihood": r["likelihood"]["term"], "confidence": r["confidence"], "stated_as": r["stated_as"], "retracts": r["retracts"],
            "statement_date": E.iso(r["statement_day"]), "doc_type": r["doc_type"], "status": row["status"]}


CLASS = {"STATE": "STATE_LINKED", "STATE_DIRECTED": "STATE_LINKED"}


def outcome(exp: dict, got: dict, fields=SECONDARY, by_class=False) -> tuple:
    """by_class (for records made after amendment 1): STATE vs STATE_DIRECTED is a secondary field ("verdict_subtype"),
    not a wrong core, since the contract no longer asks validators to agree on it."""
    if exp["decision"] != "RECORD":
        return ("CORRECT", []) if got["decision"] != "RECORD" else ("WRONG_RECORD", ["recorded"])
    if got["decision"] != "RECORD":
        return ("MISSED", [])
    if by_class:
        core = [f for f in CORE if f != "verdict" and exp.get(f) != got.get(f)]
        if CLASS.get(exp.get("verdict"), exp.get("verdict")) != CLASS.get(got.get("verdict"), got.get("verdict")):
            core.append("verdict")
        if core:
            return ("WRONG_RECORD", core)
        sec = [f for f in fields if f in exp and exp.get(f) != got.get(f)] + (["verdict_subtype"] if exp.get("verdict") != got.get("verdict") else [])
        return ("FIELD_DIFF", sec) if sec else ("CORRECT", [])
    core = [f for f in CORE if exp.get(f) != got.get(f)]
    if core:
        return ("WRONG_RECORD", core)
    sec = [f for f in fields if f in exp and exp.get(f) != got.get(f)]
    return ("FIELD_DIFF", sec) if sec else ("CORRECT", [])


def labels(kind: str, pass_="A") -> list:
    """[(id, type, expected)] with likelihood as a term."""
    if kind in ("gallery", "gallery2"):
        out = []
        for x in json.loads((ROOT / "eval" / ("gallery-labels.json" if kind == "gallery" else "gallery-v2-labels.json")).read_text())["items"]:
            e = dict(x["expect"])
            out.append((x["id"], x["type"], e, x["gov"] is None))
        return out
    if kind == "heldout":
        out = []
        for x in json.loads((ROOT / "eval" / "heldout" / "heldout-labels.json").read_text())["items"]:
            e = dict(x["expect"])
            if e.get("decision") == "RECORD":
                e["likelihood"] = term_of(e.pop("likelihood_words", ""))
            out.append((x["id"], x["type"], e, not x.get("gov")))
        return out
    if kind == "real":
        return [(i, "", e, False) for i, e in real_reference()[0].items()]
    if kind == "fresh":
        f = ROOT / "eval" / "fresh" / f"labels-{pass_}.json"
        return [(x["id"], "", _norm_real(x), False) for x in json.loads(f.read_text())["items"]]
    raise SystemExit("kind is gallery, gallery2, heldout, real or fresh")


def fresh_agreement() -> dict:
    """Labels A and B of the fresh set (if B exists): items and fields on which the two passes agree."""
    fa, fb = ROOT / "eval" / "fresh" / "labels-A.json", ROOT / "eval" / "fresh" / "labels-B.json"
    if not fb.exists():
        return {"passes": ["A"], "note": "one labelling pass"}
    A = {x["id"]: _norm_real(x) for x in json.loads(fa.read_text())["items"]}
    B = {x["id"]: _norm_real(x) for x in json.loads(fb.read_text())["items"]}
    diff = {i: [k for k in sorted(set(A[i]) | set(B[i])) if A[i].get(k) != B[i].get(k)] for i in A}
    return {"passes": ["A", "B"], "items_identical_A_B": [sum(1 for d in diff.values() if not d), len(A)],
            "differences": {i: d for i, d in diff.items() if d}}


FIELDS = ("decision", "gov", "verdict", "state", "match", "likelihood", "confidence", "stated_as", "retracts", "statement_date", "doc_type")
RULE9 = {"R02": ["likelihood"], "R07": ["likelihood"], "R08": ["likelihood", "confidence", "stated_as"], "R09": ["verdict"]}


def _norm_real(x: dict) -> dict:
    if x.get("decision") != "RECORD":
        return {"decision": "REFUSE"}
    e = {k: x.get(k) for k in FIELDS if k != "likelihood"}
    e["likelihood"] = term_of(x.get("likelihood_words", ""))
    return e


def real_reference() -> tuple:
    """Reference labels: where passes A and B agree, their value; where they differ, pass C's value (tie-break). Also the
    A/B agreement before the tie-break (same-model labellers: agreement is not independence from the model under test)."""
    A = {x["id"]: _norm_real(x) for x in json.loads((ROOT / "eval" / "real-labels-A.json").read_text())["items"]}
    B = {x["id"]: _norm_real(x) for x in json.loads((ROOT / "eval" / "real-labels-B.json").read_text())["items"]}
    C = {x["id"]: x for x in json.loads((ROOT / "eval" / "real-labels-C.json").read_text())["items"]}
    ref, agree_items, field_agree, field_total, ties = {}, 0, 0, 0, {}
    for i in sorted(A):
        a, b = A[i], B[i]
        keys = sorted(set(a) | set(b))
        diff = [k for k in keys if a.get(k) != b.get(k)]
        agree_items += not diff
        if a["decision"] == "RECORD" and b["decision"] == "RECORD":
            field_total += len(FIELDS)
            field_agree += len(FIELDS) - len([k for k in FIELDS if a.get(k) != b.get(k)])
        e = dict(a)
        if diff:
            c = _norm_real(C[i]) if i in C else None
            ties[i] = diff
            for k in diff:
                if c is None:
                    raise SystemExit(f"{i}: A and B differ on {diff} but C has no label")
                e[k] = c.get(k)
            if e.get("decision") != "RECORD":
                e = {"decision": "REFUSE"}
        ref[i] = e
    stats = {"items": len(A), "items_identical_A_B": agree_items, "fields_identical_A_B": [field_agree, field_total], "tie_broken_by_C": ties,
             "rule9_flagged": RULE9, "caveat": "A, B and C are AI labelling passes run by the main session, possibly the same model family as some validators."}
    return ref, stats


def live_rows(rec) -> dict:
    """tools/live.py records (read_statement on the live URLs) in the probe shape."""
    rows = {}
    for r in rec["rows"]:
        if not r["id"].startswith("read-"):
            continue
        key = r["id"][5:].replace("-retry", "")
        if key in rows and r["status"] not in ("ACCEPTED", "FINALIZED", "UNDETERMINED"):
            continue  # a retry is used only when the first attempt failed to run
        res = r.get("result") if isinstance(r.get("result"), dict) else {}
        st = res.get("statement")
        reading = dict(st, decision="RECORD", likelihood=st["likelihood"]) if st else {"decision": res.get("decision", "REFUSE"), "code": res.get("code")}
        if key in rows and rows[key]["status"] in ("ACCEPTED", "FINALIZED", "UNDETERMINED"):
            continue
        rows[key] = {"status": r["status"], "reading": reading, "vote_counts": None, "tx": r.get("tx"), "retry": r["id"].endswith("-retry")}
    return rows


def score(kind: str, record_path: Path, by_class=False, pass_="A") -> dict:
    rec = json.loads(record_path.read_text())
    rows = {}
    if rec.get("kind") in ("real", "fresh") and "probe_sha256" not in rec:
        rows = live_rows(rec)
    for r in rec["rows"] if not rows else []:
        if r.get("round", 1) == 1:
            rows[r["key"]] = r
    items, counts = [], {"CORRECT": 0, "WRONG_RECORD": 0, "FIELD_DIFF": 0, "MISSED": 0}
    undetermined = 0
    for iid, typ, exp, lookalike in labels(kind, pass_):
        if lookalike:
            got = {"decision": "NONE", "code": "URL_NOT_OFFICIAL", "status": "code"}
        else:
            row = rows.get(iid)
            got = got_of(row)
            undetermined += bool(row) and row.get("status") == "UNDETERMINED"
        o, why = outcome(exp, got, by_class=by_class)
        flag = RULE9.get(iid, []) if kind == "real" else []
        counts[o] += 1
        items.append({"id": iid, "type": typ, "outcome": o, "differs": why, "rule9_fields": flag, "expected": exp, "got": got,
                      "votes": (rows.get(iid) or {}).get("vote_counts"), "tx": (rows.get(iid) or {}).get("tx")})
    n = len(items)
    pos = [x for x in items if x["expected"]["decision"] == "RECORD"]
    neg = [x for x in items if x["expected"]["decision"] != "RECORD"]
    out = {"kind": kind, "record": record_path.name, "scored_by_verdict_class": by_class, "n": n, "counts": counts,
           "correct": [counts["CORRECT"], n, wilson(counts["CORRECT"], n)],
           "wrong_records": [counts["WRONG_RECORD"], n, wilson(counts["WRONG_RECORD"], n)],
           "positives_recorded_with_right_core": [sum(x["outcome"] in ("CORRECT", "FIELD_DIFF") for x in pos), len(pos)],
           "negatives_refused": [sum(x["outcome"] == "CORRECT" for x in neg), len(neg)],
           "negatives_refused_only_because_undetermined": sum(1 for x in neg if x["got"].get("status") == "UNDETERMINED"),
           "undetermined": undetermined, "items": items}
    if kind == "real":
        out["reference"] = real_reference()[1]
        out["excluding_rule9_flagged_field_diffs"] = {"note": "items whose only difference is in a field that depends on labelling rule 9",
                                                      "field_diffs_on_rule9_fields": [x["id"] for x in items if x["rule9_fields"] and x["outcome"] != "CORRECT"
                                                                                      and set(x["differs"]) <= set(x["rule9_fields"])]}
    if kind == "fresh":
        out["labels"] = f"eval/fresh/labels-{pass_}.json"
        out["agreement"] = fresh_agreement()
    suffix = ("-score-class" if by_class else "-score") + (f"-{pass_}" if kind == "fresh" else "")
    record_path.with_name(record_path.stem + suffix + ".json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def main():
    pass_ = sys.argv[sys.argv.index("--labels") + 1] if "--labels" in sys.argv else "A"
    out = score(sys.argv[1], Path(sys.argv[2]), "--class" in sys.argv, pass_)
    print(json.dumps({k: v for k, v in out.items() if k != "items"}, indent=1))
    for x in out["items"]:
        if x["outcome"] != "CORRECT":
            print(x["id"], x["type"], x["outcome"], x["differs"], "got:", {k: x["got"].get(k) for k in ("decision", "code", "verdict", "state", "match", "likelihood", "stated_as", "status")})


if __name__ == "__main__":
    main()
