#!/usr/bin/env python3
"""Can Studio's validators read real official statement pages, and what text do they get? One probe contract per
group of URLs (contracts/eval/fetch_probe.py). Resumable: URLs already answered in the record are skipped.

    LIVE_KEY_DIR=<your key folder> python tools/probe_fetch.py <tag> <urls.txt> [get|render]

Writes eval/records/fetch-probe-<tag>.json as it goes (tx hash, status, decoded result with the cleaned text).
"""
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio as S  # noqa: E402
from studio import log, utc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LOCK = threading.Lock()


def main():
    tag, listfile = sys.argv[1], sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else "get"
    urls = [u.strip() for u in Path(listfile).read_text().splitlines() if u.strip() and not u.startswith("#")]
    path = ROOT / "eval" / "records" / f"fetch-probe-{tag}.json"
    out = json.loads(path.read_text()) if path.exists() else {"tag": tag, "started": utc(), "runs": []}
    done = {(r["url"], r["mode"]) for r in out["runs"] if r.get("status") in ("ACCEPTED", "FINALIZED")}
    todo = [u for u in urls if (u, mode) not in done]
    log(f"{len(todo)} of {len(urls)} to probe in mode {mode}")
    if not todo:
        return
    groups = [todo[i::4] for i in range(min(4, len(todo)))]
    S.make_accounts(f"probe-{tag}-{mode}-{len(out['runs'])}", [f"p{i}" for i in range(len(groups))], fund=50)
    code = (ROOT / "contracts" / "eval" / "fetch_probe.py").read_text()

    def flush():
        with LOCK:
            path.write_text(json.dumps(out, indent=1, ensure_ascii=False))

    def one(ig):
        i, us = ig
        role = f"p{i}"
        tx_d, addr, res = S._backoff(lambda: S.deploy(role, code, []), "deploy")
        log(f"[p{i}] probe at {addr} {res.get('status')} {res.get('execution')}")
        for u in us:
            try:
                tx, r = S.send(role, addr, "probe", [u, mode])
            except Exception as e:  # noqa: BLE001
                tx, r = None, {"status": "SEND_FAILED", "result": str(e)[:200], "votes": {}}
            res_ = r.get("result")
            short = {k: v for k, v in res_.items() if k != "text"} if isinstance(res_, dict) else str(res_)[:200]
            log(f"{mode:6} {r['status']:12} {u[:90]} -> {json.dumps(short)[:200]}")
            with LOCK:
                out["runs"].append({"url": u, "mode": mode, "contract": addr, "deploy_tx": tx_d, "tx": tx, "status": r["status"],
                                    "at": utc(), "result": res_})
            flush()

    with ThreadPoolExecutor(max_workers=len(groups)) as ex:
        list(ex.map(one, enumerate(groups)))
    out["finished"] = utc()
    flush()
    log("written")


if __name__ == "__main__":
    main()
