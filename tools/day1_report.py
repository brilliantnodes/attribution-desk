#!/usr/bin/env python3
"""Day-1 agreement test report (pre-set gate: about 75% exact agreement).

    python tools/day1_report.py eval/records/probe-day1-<tag>.json

Three measures, all on the full canonical reading (government, verdict, state, incident match, likelihood term,
confidence, stated-as, retraction, statement day, document type; any refusal counts as one reading "REFUSE"):
  1. validator agreement: of the validators that voted on a reading, the share that agreed with the leader (a
     validator agrees only if its own reading is identical);
  2. run-to-run: items whose leader reading was identical in round 1 and round 2;
  3. agreed readings: transactions that reached agreement (ACCEPTED) rather than UNDETERMINED.
Writes the summary next to the record (<record>-report.json).
"""
import json
import sys
from pathlib import Path


def main():
    p = Path(sys.argv[1])
    d = json.loads(p.read_text())
    rows = [r for r in d["rows"] if r.get("status") in ("ACCEPTED", "FINALIZED", "UNDETERMINED")]
    agree = sum(r["vote_counts"]["agree"] for r in rows)
    dis = sum(r["vote_counts"]["disagree"] for r in rows)
    by = {}
    for r in rows:
        by.setdefault(r["key"], {})[r["round"]] = r
    pairs = [(k, v[1], v[2]) for k, v in sorted(by.items()) if 1 in v and 2 in v]
    same = [k for k, a, b in pairs if a["canonical"] == b["canonical"]]
    acc = [r for r in rows if r["status"] in ("ACCEPTED", "FINALIZED")]
    per = []
    for k, a, b in pairs:
        per.append({"key": k, "r1": a["canonical"], "r1_status": a["status"], "r1_votes": a["vote_counts"], "r2": b["canonical"],
                    "r2_status": b["status"], "r2_votes": b["vote_counts"], "same": a["canonical"] == b["canonical"]})
    out = {"record": p.name, "readings": len(rows), "validator_votes": {"agree": agree, "disagree": dis,
           "share": round(agree / (agree + dis), 3) if agree + dis else None},
           "run_to_run_identical": {"items": len(pairs), "identical": len(same), "share": round(len(same) / len(pairs), 3) if pairs else None},
           "agreed_transactions": {"of": len(rows), "accepted": len(acc), "share": round(len(acc) / len(rows), 3) if rows else None},
           "gate": "about 75% on each measure", "items": per}
    out["gate_pass"] = all(x is not None and x >= 0.75 for x in (out["validator_votes"]["share"], out["run_to_run_identical"]["share"],
                                                                   out["agreed_transactions"]["share"]))
    p.with_name(p.stem + "-report.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "items"}, indent=1))
    for x in per:
        if not x["same"] or "UNDETERMINED" in (x["r1_status"], x["r2_status"]):
            print(x["key"], x["r1_status"], x["r1"][:5], x["r1_votes"], "|", x["r2_status"], x["r2"][:5], x["r2_votes"])


if __name__ == "__main__":
    main()
