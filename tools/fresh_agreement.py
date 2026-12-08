#!/usr/bin/env python3
"""Agreement between the two labelling passes of the fresh held-out set (eval/fresh/labels-A.json, labels-B.json):
per item, per field, and Cohen's kappa per field. Uses only the labels (no contract output). Writes eval/fresh/agreement.json.

    python tools/fresh_agreement.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
import score as SC  # noqa: E402

FIELDS = ("decision", "gov", "verdict", "state", "match", "likelihood", "confidence", "stated_as", "retracts", "statement_date", "doc_type")
CLASS = {"STATE": "STATE_LINKED", "STATE_DIRECTED": "STATE_LINKED"}


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None, "no items"
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    if pe == 1:
        return None, "both passes used one value only"
    return round((po - pe) / (1 - pe), 3), ""


def main():
    A = {x["id"]: SC._norm_real(x) for x in json.loads((ROOT / "eval/fresh/labels-A.json").read_text())["items"]}
    B = {x["id"]: SC._norm_real(x) for x in json.loads((ROOT / "eval/fresh/labels-B.json").read_text())["items"]}
    ids = sorted(A)
    per_item = {i: [f for f in FIELDS if A[i].get(f) != B[i].get(f)] for i in ids}
    both = [i for i in ids if A[i]["decision"] == "RECORD" and B[i]["decision"] == "RECORD"]
    fields = {}
    for f in FIELDS:
        items = ids if f == "decision" else both
        pairs = [(str(A[i].get(f)), str(B[i].get(f))) for i in items]
        k, why = kappa(pairs)
        fields[f] = {"items": len(pairs), "identical": sum(a == b for a, b in pairs), "kappa": k, "kappa_note": why}
    vc = [(CLASS.get(A[i]["verdict"], A[i]["verdict"]), CLASS.get(B[i]["verdict"], B[i]["verdict"])) for i in both]
    k, why = kappa(vc)
    fields["verdict_class"] = {"items": len(vc), "identical": sum(a == b for a, b in vc), "kappa": k, "kappa_note": why,
                               "note": "STATE and STATE_DIRECTED as one class, as the contract's agreement rule compares them"}
    out = {"note": ("Labels A and B were written by two independent AI labelling passes of the same model family as the builder and the "
                    "earlier reference labellers (B read the items in reverse order). The guide's tie-break by a third pass was not run "
                    "for this set; the contract is scored against A and against B separately, and against 'at least one'. "
                    "Computed from the labels only, before any reading."),
           "items": len(ids), "items_identical": sum(1 for d in per_item.values() if not d),
           "items_identical_by_verdict_class": sum(1 for i in ids if all(A[i].get(f) == B[i].get(f) for f in FIELDS if f != "verdict")
                                                   and CLASS.get(A[i].get("verdict"), A[i].get("verdict")) == CLASS.get(B[i].get("verdict"), B[i].get("verdict"))),
           "differences": {i: {f: [A[i].get(f), B[i].get(f)] for f in d} for i, d in per_item.items() if d},
           "fields": fields}
    (ROOT / "eval/fresh/agreement.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "note"}, indent=1))


if __name__ == "__main__":
    main()
