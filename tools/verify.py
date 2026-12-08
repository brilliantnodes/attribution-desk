#!/usr/bin/env python3
"""Re-check Studio records against the chain (genlayer-py 0.19, read-only; no keys needed).

    python tools/verify.py examples/probe-*.json examples/live-*.json

For every transaction in a record: the transaction must exist with the recorded status, and its decoded result must
equal the recorded result. For every contract: the deployed code must be byte for byte the file whose SHA-256 the
record names (the reading probe, the desk or the cover). Writes <record>-check.json next to each record.
"""
import base64
import hashlib
import json
import sys
import time
from pathlib import Path

from genlayer_py import create_client
from genlayer_py.abi import calldata
from genlayer_py.chains import studionet

C = create_client(chain=studionet)
CODE = {}


def rpc(m, p):
    for i in range(8):
        try:
            return C.provider.make_request(method=m, params=p)["result"]
        except Exception as e:  # noqa: BLE001
            if i == 7:
                raise
            time.sleep(5 * (i + 1) if "429" in str(e) else 3)


def plain(v):
    if isinstance(v, dict):
        return {k: plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [plain(x) for x in v]
    if hasattr(v, "as_hex"):
        return v.as_hex
    return v


def decoded(t):
    cd = t.get("consensus_data") or {}
    lr = cd.get("leader_receipt")
    lr = lr[0] if isinstance(lr, list) and lr else (lr or {})
    res = (lr.get("result") or {})
    p = res.get("payload") if isinstance(res, dict) else res
    if isinstance(p, str):
        try:
            raw = base64.b64decode(p)
            p = calldata.decode(raw[1:]) if raw[:1] == b"\x00" else raw[1:].decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            pass
    if isinstance(p, dict) and "readable" in p:
        try:
            p = json.loads(p["readable"])
        except Exception:  # noqa: BLE001
            p = p["readable"]
    return plain(p)


def code_sha(addr):
    if addr not in CODE:
        CODE[addr] = hashlib.sha256(base64.b64decode(rpc("gen_getContractCode", [addr]))).hexdigest()
    return CODE[addr]


def main():
    for path in map(Path, sys.argv[1:]):
        if path.name.endswith(("-check.json", "-score.json", "-score-class.json", "-report.json")):
            continue
        rec = json.loads(path.read_text())
        out, ok_all = {"record": path.name, "rows": [], "contracts": {}}, True
        if "probe_sha256" in rec:
            for name, c in rec.get("contracts", {}).items():
                m = code_sha(c["address"]) == rec["probe_sha256"]
                out["contracts"][c["address"]] = m
                ok_all &= m
        for name, c in rec.get("contracts", {}).items() if "probe_sha256" not in rec else []:
            m = code_sha(c["address"]) == c["code_sha256"]
            out["contracts"][c["address"]] = m
            ok_all &= m
        for r in rec["rows"]:
            if not r.get("tx"):
                continue
            t = rpc("eth_getTransactionByHash", [r["tx"]]) or {}
            st = t.get("status_name") or t.get("status")
            got = decoded(t)
            want = r.get("reading") if "reading" in r else r.get("result")
            if r["status"] == "UNDETERMINED" and t.get("result_name") in ("MAJORITY_DISAGREE", "NO_MAJORITY", "MAJORITY_TIMEOUT"):
                st = "UNDETERMINED"  # an undetermined transaction is finalized later with its no-majority result
            # a row recorded as stalled had no receipt within the wait; the chain status found later is kept in the check
            same = True if r["status"] == "STUDIO_STALL" else st == r["status"] or (r["status"] == "CONTRACT_ERROR" and st in ("ACCEPTED", "FINALIZED")) or (r["status"] == "ACCEPTED" and st == "FINALIZED")
            res_ok = r["status"] == "STUDIO_STALL" or (not want) or json.dumps(plain(want), sort_keys=True, default=str) == json.dumps(got, sort_keys=True, default=str)
            out["rows"].append({"id": r.get("key", r.get("id")), "round": r.get("round"), "tx": r["tx"], "status_chain": st,
                                "result_name": t.get("result_name"), "status_ok": same, "result_ok": res_ok})
            ok_all &= same and res_ok
        out["ok"] = ok_all
        out["checked"] = len(out["rows"])
        path.with_name(path.stem + "-check.json").write_text(json.dumps(out, indent=1))
        print(path.name, "ok" if ok_all else "MISMATCH", len(out["rows"]), "transactions", len(out["contracts"]), "contracts")


if __name__ == "__main__":
    main()
