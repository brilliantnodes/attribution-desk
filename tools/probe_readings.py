#!/usr/bin/env python3
"""Readings on GenLayer Studio through the reading probe (contracts/eval/reading_probe.py): the contract's own
prompt, code checks and agreement rule, with the page text sent in the transaction. Used for the Day-1 agreement
test, the trap gallery, the held-out traps and the real-statement set.

    LIVE_KEY_DIR=<key folder> python tools/probe_readings.py <set> <tag> [--rounds 2] [--groups 4] [--only id,id]

<set> is pilot, day1, gallery, heldout or real (built by eval/sets.py). Resumable: a (key, round) already answered
(ACCEPTED or FINALIZED, or UNDETERMINED) in examples/probe-<set>-<tag>.json is not sent again; a run cut short is
finished by running the same command. Before sending, a key whose last send has no receipt yet is looked up on chain
by its hash, so nothing is sent twice.
"""
import hashlib
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio as S  # noqa: E402
from studio import log, utc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
import sets as SETS  # noqa: E402

PROBE = ROOT / "contracts" / "eval" / "reading_probe.py"
LOCK = threading.Lock()
FINAL = ("ACCEPTED", "FINALIZED", "UNDETERMINED")
REAL_SETS = ("real", "day1", "fresh")


def votes_of(v) -> dict:
    out = {"agree": 0, "disagree": 0, "timeout": 0, "other": 0}
    for _addr, x in (v or {}).items():
        x = str(x).lower()
        k = "agree" if x == "agree" else ("disagree" if x == "disagree" else ("timeout" if "timeout" in x else "other"))
        out[k] += 1
    return out


def canon(r) -> list:
    if not isinstance(r, dict) or r.get("decision") != "RECORD":
        return ["REFUSE"]
    return ["RECORD", r.get("gov"), r.get("verdict"), r.get("state"), r.get("match"), (r.get("likelihood") or {}).get("term"),
            r.get("confidence"), r.get("stated_as"), r.get("retracts"), r.get("statement_day"), r.get("doc_type")]


def main():
    a = sys.argv[1:]
    set_name, tag = a[0], a[1]
    rounds = int(a[a.index("--rounds") + 1]) if "--rounds" in a else 1
    ngroups = int(a[a.index("--groups") + 1]) if "--groups" in a else 4
    only = a[a.index("--only") + 1].split(",") if "--only" in a else None
    items = [i for i in SETS.build(set_name) if not only or i["key"] in only]
    # real-world sets (real government statements) are evaluation records and live under eval/records
    path = (ROOT / "eval" / "records" if set_name in REAL_SETS else ROOT / "examples") / f"probe-{set_name}-{tag}.json"
    probe_sha = hashlib.sha256(PROBE.read_bytes()).hexdigest()
    if path.exists():
        rec = json.loads(path.read_text())
        if rec["probe_sha256"] != probe_sha:
            raise SystemExit("the probe changed since this record was started: use a new tag")
    else:
        rec = {"set": set_name, "tag": tag, "probe_sha256": probe_sha,
               "contract_sha256": hashlib.sha256((ROOT / "contracts" / "attribution_desk.py").read_bytes()).hexdigest(),
               "set_sha256": SETS.digest(items), "started": utc(), "contracts": {}, "rows": []}

    def flush():
        with LOCK:
            path.write_text(json.dumps(rec, indent=1, ensure_ascii=False, default=str))

    flush()
    pending = [r for r in rec["rows"] if r.get("status") == "SENT" and r.get("tx")]
    if pending:  # a run cut short: look its unanswered sends up on chain before anything is sent again
        from genlayer_py import create_client
        from genlayer_py.chains import studionet
        rc = create_client(chain=studionet)
        for r in pending:
            try:
                t = S._tx(rc, r["tx"])
            except Exception:  # noqa: BLE001
                t = {}
            st = t.get("status_name") or t.get("status")
            if st in S.DONE:
                res = S.result(t)
                out = res.get("result") if isinstance(res.get("result"), dict) else {}
                r.update({"status": res.get("status"), "execution": res.get("execution"), "reading": out, "canonical": canon(out),
                          "votes": res.get("votes") or {}, "vote_counts": votes_of(res.get("votes")), "resolved_later": utc()})
                log(f"resolved {r['key']}-{r['round']} on chain: {r['status']}")
            else:
                r["status"] = "SENT_UNRESOLVED"  # still not final: counted as sent, never re-sent under this tag
        flush()
    done = {(r["key"], r["round"]) for r in rec["rows"] if r.get("status") in FINAL + ("SENT_UNRESOLVED",)}
    todo = [(i, rnd) for rnd in range(1, rounds + 1) for i in items if (i["key"], rnd) not in done]
    log(f"{len(todo)} readings to send ({len(items)} items x {rounds} rounds, {len(done)} done)")
    if not todo:
        return
    groups = [todo[g::ngroups] for g in range(min(ngroups, len(todo)))]
    S.make_accounts(f"probe-{set_name}-{tag}-{len(rec['rows'])}", [f"p{g}" for g in range(len(groups))], fund=200)
    code = PROBE.read_text()

    def run_group(ig):
        g, work = ig
        role = f"p{g}"
        addr = None
        for item, rnd in work:
            if addr is None:
                tx, addr, res = S._backoff(lambda: S.deploy(role, code, []), "deploy")
                with LOCK:
                    rec["contracts"][f"{role}-{len(rec['rows'])}"] = {"address": addr, "deploy_tx": tx, "status": res.get("status")}
                flush()
                if res.get("execution") != "SUCCESS":
                    log(f"[{role}] deploy failed {res}")
                    return
            t0 = time.time()
            args = [f"{item['key']}-{rnd}", item["text"], item["gov"], item["registry"], item["incident"], item["today"]]
            try:
                c, acct = S.ACCTS[role]
                fees = S._backoff(lambda: S._fees(c, acct, addr, "probe", args, 0), "fees")
                tx = S._backoff(lambda: c.write_contract(address=addr, function_name="probe", args=args, value=0, fees=fees), "probe")
                with LOCK:
                    rec["rows"].append({"key": item["key"], "round": rnd, "tx": tx, "status": "SENT", "at": utc(), "contract": addr})
                flush()
                try:
                    res = S.result(S.wait(c, tx, seconds=900))
                except RuntimeError:
                    res = {"status": "STUDIO_STALL", "result": None, "votes": {}}
                    addr = None  # a stalled queue: the next reading gets a fresh probe
            except Exception as e:  # noqa: BLE001
                tx, res = None, {"status": "SEND_FAILED", "result": str(e)[:200], "votes": {}}
            out = res.get("result") if isinstance(res.get("result"), dict) else {}
            row = {"key": item["key"], "round": rnd, "tx": tx, "status": res.get("status"), "execution": res.get("execution"),
                   "reading": out, "canonical": canon(out), "votes": res.get("votes") or {}, "vote_counts": votes_of(res.get("votes")),
                   "seconds": round(time.time() - t0), "at": utc(), "contract": addr}
            with LOCK:
                rec["rows"] = [r for r in rec["rows"] if not (r["key"] == item["key"] and r["round"] == rnd and r["status"] == "SENT")]
                rec["rows"].append(row)
            flush()
            log(f"[{role} {item['key']}-{rnd}] {row['status']} {row['canonical'][:6]} {(out or {}).get('code')} votes={row['vote_counts']}")

    with ThreadPoolExecutor(max_workers=len(groups)) as ex:
        list(ex.map(run_group, enumerate(groups)))
    rec["finished"] = utc()
    flush()
    log("finished")


if __name__ == "__main__":
    main()
