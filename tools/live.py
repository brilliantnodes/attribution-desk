#!/usr/bin/env python3
"""Attribution Desk end to end on GenLayer Studio: the real contract fetching real official pages from their true
hosts, and the fictional composition story with the example cover.

    LIVE_KEY_DIR=<key folder> python tools/live.py real <tag>     # evaluation registry; read_statement on the live official
                                                                   # URLs of eval/real-set.json (record in eval/records/)
    LIVE_KEY_DIR=<key folder> python tools/live.py story <tag>    # fictional desk + ParametricCyberCover (needs GitHub Pages)
    LIVE_KEY_DIR=<key folder> python tools/live.py try <tag>      # the demo page's contract (fictional registry, two incidents)
    LIVE_KEY_DIR=<key folder> python tools/live.py bigcover <tag> # the cover against a registry far past 4.4 KB
    LIVE_KEY_DIR=<key folder> python tools/live.py fresh <tag>    # the fresh held-out set (eval/fresh/), run once

Resumable: every step has an id; a step already answered in examples/live-<kind>-<tag>.json (eval/records/ for real) is skipped, and a step
whose send has no receipt yet is looked up on chain by its hash before anything is sent again. The deploying account's
key stays in LIVE_KEY_DIR (never printed), so a run cut short continues with the same account and contracts.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio as S  # noqa: E402
from studio import log, utc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
DESK = ROOT / "contracts" / "attribution_desk.py"
COVER = ROOT / "contracts" / "examples" / "cyber_cover.py"
FINAL = ("ACCEPTED", "FINALIZED", "UNDETERMINED", "CANCELED", "LEADER_TIMEOUT", "VALIDATORS_TIMEOUT")


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


class Run:
    def __init__(self, kind: str, tag: str, head: dict):
        # runs on real government pages are evaluation records (eval/records); fictional runs are examples
        self.path = (ROOT / "eval" / "records" if kind in ("real", "fresh") else ROOT / "examples") / f"live-{kind}-{tag}.json"
        self.stem = f"live-{kind}-{tag}"
        if self.path.exists():
            self.data = json.loads(self.path.read_text())
        else:
            self.data = dict(head, kind=kind, tag=tag, started=utc(), contracts={}, rows=[])
        self.flush()

    def flush(self):
        self.path.write_text(json.dumps(self.data, indent=1, ensure_ascii=False, default=str))

    def row(self, sid):
        for r in self.data["rows"]:
            if r["id"] == sid:
                return r
        return None

    def account(self, role):
        f = S.KEY_DIR / f"studio-{self.stem}.json"
        if f.exists() and role in json.loads(f.read_text()):
            S.load_account(self.stem, role)
        else:
            S.make_accounts(self.stem, [role], fund=500)

    def deploy(self, name, role, code_path, args):
        if name in self.data["contracts"]:
            return self.data["contracts"][name]["address"]
        tx, addr, res = S._backoff(lambda: S.deploy(role, code_path.read_text(), args), "deploy")
        if res.get("execution") != "SUCCESS":
            raise RuntimeError(f"deploy {name}: {res}")
        self.data["contracts"][name] = {"address": addr, "tx": tx, "code_sha256": sha_file(code_path), "at": utc()}
        self.flush()
        log(f"deployed {name} at {addr}")
        return addr

    def step(self, sid, role, addr, fn, args, seconds=900):
        r = self.row(sid)
        if r and r["status"] in FINAL:
            return r
        c, a = S.ACCTS[role]
        if r and r.get("tx"):  # sent before a restart: look it up on chain first
            t = S._tx(c, r["tx"])
            st = t.get("status_name") or t.get("status")
            if st in FINAL:
                res = S.result(t)
                r.update(self._fields(res))
                self.flush()
                return r
            from datetime import datetime, timezone
            age = time.time() - datetime.strptime(r["sent"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
            if age > 600:  # pending for over ten minutes: the contract's queue is stalled on Studio
                r.update({"status": "STUDIO_STALL", "note": f"still {st} after {round(age)} s; later steps use a fresh desk", "done": utc()})
                self.flush()
                return r
            try:
                res = S.result(S.wait(c, r["tx"], seconds=seconds))
            except RuntimeError:
                res = {"status": "STUDIO_STALL", "execution": None, "result": None, "votes": {}}
            r.update(self._fields(res))
            self.flush()
            return r
        fees = S._backoff(lambda: S._fees(c, a, addr, fn, args, 0), "fees")
        rot = {} if self.data.get("consensus_max_rotations") is None else {"consensus_max_rotations": self.data["consensus_max_rotations"]}
        tx = S._backoff(lambda: c.write_contract(address=addr, function_name=fn, args=args, value=0, fees=fees, **rot), fn)
        r = {"id": sid, "fn": fn, "args": [x if not isinstance(x, str) or len(x) < 400 else x[:400] + "..." for x in args], "contract": addr,
             "tx": tx, "status": "SENT", "sent": utc()}
        self.data["rows"].append(r)
        self.flush()
        try:
            res = S.result(S.wait(c, tx, seconds=seconds))
        except RuntimeError:
            res = {"status": "STUDIO_STALL", "execution": None, "result": None, "votes": {}}
        r.update(self._fields(res))
        self.flush()
        out = r.get("result")
        log(f"[{sid}] {r['status']} {r.get('execution')} {json.dumps(out, default=str)[:220] if out is not None else ''}")
        return r

    @staticmethod
    def _fields(res):
        out = res.get("result")
        status = res.get("status")
        if status in ("ACCEPTED", "FINALIZED") and res.get("execution") != "SUCCESS":
            status = "CONTRACT_ERROR"
        return {"status": status, "execution": res.get("execution"), "result": out if isinstance(out, (dict, list, str, int, bool)) else None,
                "votes": res.get("votes") or {}, "done": utc()}


def real(tag, kind="real", files=("eval/real-registry.json", "eval/real-incidents.json", "eval/real-set.json")):
    """read_statement on the live official URLs of a real set: kind "real" (eval/real-*.json) or "fresh" (eval/fresh/)."""
    reg = json.loads((ROOT / files[0]).read_text())
    incs = json.loads((ROOT / files[1]).read_text())
    items = json.loads((ROOT / files[2]).read_text())["items"]
    run = Run(kind, tag, {"desk_sha256": sha_file(DESK), "registry_sha256": sha_file(ROOT / files[0]), "incidents_sha256": sha_file(ROOT / files[1]),
                            "set_sha256": sha_file(ROOT / files[2]),
                            "note": "read_statement on the live official URLs (fetch mode per source from the registry); after a stalled "
                                    "transaction the remaining readings use a fresh desk with the same code and incidents"}
              | ({} if tag in ("l1", "l2", "l3", "l4", "f1") else
                 {"consensus_max_rotations": 0,
                  "note_rotations": "one leader per transaction: a reading the validators reject is not retried with another leader"}))
    run.account("desk")
    state = {"n": 0}

    def desk():
        name = "desk" if state["n"] == 0 else f"desk{state['n']}"
        addr = run.deploy(name, "desk", DESK, [json.dumps(reg)])
        for iid in sorted(set(i["incident"] for i in items)):
            sid = f"create-{iid}" if state["n"] == 0 else f"create-{iid}@{name}"
            run.step(sid, "desk", addr, "create_incident", [iid, json.dumps(incs[iid])])
        return addr

    # resume on the newest desk recorded
    names = [k for k in run.data["contracts"] if k.startswith("desk")]
    state["n"] = max([0] + [int(k[4:]) for k in names if k[4:].isdigit()])
    addr = desk()

    def read(sid, it):
        nonlocal addr
        r = run.step(sid, "desk", addr, "read_statement", [it["incident"], it["url"]])
        if r["status"] == "STUDIO_STALL":
            state["n"] += 1
            addr = desk()
        return r

    for it in items:
        read(f"read-{it['id']}", it)
    for it in items:  # one retry for a reading that could not run (GenVM's web module failed, or the queue stalled)
        r = run.row(f"read-{it['id']}")
        if r and (r["status"] == "STUDIO_STALL" or (r["status"] == "CONTRACT_ERROR" and "SENDING_REQUEST" in str(r.get("result")))):
            read(f"read-{it['id']}-retry", it)
    views = {}
    for iid in sorted(set(i["incident"] for i in items)):
        try:
            views[iid] = S.view(addr, "attribution_statuses", [iid, 0])
        except Exception as e:  # noqa: BLE001
            views[iid] = {"error": str(e)[:200]}
    run.data["views"] = views
    run.data["views_desk"] = addr
    run.data["finished"] = utc()
    run.flush()


def story(tag):
    """The public story (PUBLIC_REGISTRY: Calder, Orvanda, Lumen Isles; affected computers in Calder and Orvanda).
    Reads the trap pages g16 (Calder: investigation continues, refused), g07 (the Lumen Isles blame Varn: a third
    country), g01 (Calder blames Varn) and g02 (Orvanda blames Kestria), with both example covers asked after each."""
    import fictional_world as W
    labels = {x["id"]: x for x in json.loads((ROOT / "eval" / "gallery-v2-labels.json").read_text())["items"]}
    head = {"desk_sha256": sha_file(DESK), "cover_sha256": sha_file(COVER), "registry": "PUBLIC_REGISTRY"}
    if tag not in ("s1", "s2", "s3"):
        head["consensus_max_rotations"] = 0  # from s4 (17 Dec 2026): one leader per transaction, no hidden retries
    run = Run("story", tag, head)
    run.account("desk")
    desk = run.deploy("desk", "desk", DESK, [json.dumps(W.PUBLIC_REGISTRY)])
    run.step("create-LANTERN", "desk", desk, "create_incident", ["LANTERN", json.dumps(W.PUBLIC_LANTERN)])
    inc = S.view(desk, "get_incident", ["LANTERN"])
    pins = {"creator": inc["creator"], "config_sha256": inc["config_sha256"], "registry_sha256": S.view(desk, "totals", [])["registry_sha256"]}
    run.data["pins"] = pins
    c23 = run.deploy("cover2023", "desk", COVER, [desk, "LANTERN", json.dumps(pins), "CAL,ORV", "LMA5567A_2023", 30, True, 1000])
    c21 = run.deploy("cover2021", "desk", COVER, [desk, "LANTERN", json.dumps(pins), "CAL,ORV", "LMA5567_2021", 30, True, 1000])
    run.step("assess-2023-before", "desk", c23, "assess", [])
    run.step("assess-2021-before", "desk", c21, "assess", [])
    for gid in ("g16", "g07", "g01", "g02"):
        run.step(f"read-{gid}", "desk", desk, "read_statement", ["LANTERN", labels[gid]["url"]])
        run.step(f"assess-2023-after-{gid}", "desk", c23, "assess", [])
        run.step(f"assess-2021-after-{gid}", "desk", c21, "assess", [])
    run.data["views"] = {"statuses": S.view(desk, "attribution_statuses", ["LANTERN", 0]),
                         "statuses_issued_2026-11-15": S.view(desk, "attribution_statuses_issued", ["LANTERN", "2026-11-15"]),
                         "statuses_issued_2026-11-30": S.view(desk, "attribution_statuses_issued", ["LANTERN", "2026-11-30"]),
                         "cover2023": S.view(c23, "status", []), "cover2021": S.view(c21, "status", []),
                         "log2023": S.view(c23, "get_log", []), "log2021": S.view(c21, "get_log", []), "rules": S.view(desk, "get_rules", [])}
    run.data["finished"] = utc()
    run.flush()


def try_contract(tag):
    """The demo page's contract: the public registry, the Lantern Grid outage and the Harbor Rail outage."""
    import fictional_world as W
    old_tags = ("t1", "t2", "t3", "t4", "t5", "t6")
    head = {"desk_sha256": sha_file(DESK), "registry": "PUBLIC_REGISTRY"}
    if tag not in old_tags:
        head["consensus_max_rotations"] = 0  # from t7 (17 Dec 2026): one leader per transaction, no hidden retries
    run = Run("try", tag, head)
    run.account("desk")
    desk = run.deploy("desk", "desk", DESK, [json.dumps(W.PUBLIC_REGISTRY)])
    run.step("create-LANTERN", "desk", desk, "create_incident", ["LANTERN", json.dumps(W.PUBLIC_LANTERN)])
    run.step("create-HARBOR", "desk", desk, "create_incident", ["HARBOR", json.dumps(W.HARBOR)])
    if tag not in old_tags:
        # the steward's case (17 Dec 2026): the first read of a statement blaming a state-directed group (g04: Calder says
        # a group acting at Varn's direction did it). Recorded only if every validator's own reading is STATE_DIRECTED.
        run.step("read-g04-directed-group", "desk", desk, "read_statement", ["LANTERN", W.SITE + "gov/calder/gallery/g04.html"])
        run.data["views_after_g04"] = {"status_CAL": S.view(desk, "attribution_status", ["LANTERN", "CAL", 0])}
        run.flush()
    if tag not in ("t1", "t2", "t3", "t4"):
        # the audit's H2 case on the live contract: an attribution, then a withdrawal that adds "the investigation continues"
        run.step("read-g01", "desk", desk, "read_statement", ["LANTERN", W.SITE + "gov/calder/gallery/g01.html"])
        run.step("read-withdrawal-continues", "desk", desk, "read_statement", ["LANTERN", W.SITE + "gov/calder/notes/2026-12-03-lantern-withdrawal.html"])
        if tag not in ("t5",):
            # the steward's case (16 Dec 2026): a second page that withdraws the attribution again keeps WITHDRAWN
            run.step("read-second-withdrawal", "desk", desk, "read_statement",
                     ["LANTERN", W.SITE + "gov/calder/notes/2026-12-10-lantern-withdrawal-reaffirmed.html"])
        run.data["views"] = {"statuses": S.view(desk, "attribution_statuses", ["LANTERN", 0])}
    run.data["finished"] = utc()
    run.flush()


def bigcover(tag):
    """The cover against a registry far past 4.4 KB (fictional_world.big_public_registry, 24 governments): deploy, open
    the incident, ask the 2023 cover, read g01 (Calder blames Varn), ask again, and read every view once."""
    import fictional_world as W
    labels = {x["id"]: x for x in json.loads((ROOT / "eval" / "gallery-v2-labels.json").read_text())["items"]}
    reg = W.big_public_registry()
    run = Run("bigcover", tag, {"desk_sha256": sha_file(DESK), "cover_sha256": sha_file(COVER), "registry": "big_public_registry",
                                "registry_json_bytes": len(json.dumps(reg))})
    run.account("desk")
    desk = run.deploy("desk", "desk", DESK, [json.dumps(reg)])
    run.step("create-LANTERN", "desk", desk, "create_incident", ["LANTERN", json.dumps(W.PUBLIC_LANTERN)])
    inc = S.view(desk, "get_incident", ["LANTERN"])
    stored = S.view(desk, "get_registry", [])
    pins = {"creator": inc["creator"], "config_sha256": inc["config_sha256"], "registry_sha256": S.view(desk, "totals", [])["registry_sha256"]}
    run.data["pins"] = pins
    run.data["stored_registry_bytes"] = len(json.dumps({k: v for k, v in stored.items() if k != "sha256"}, sort_keys=True, separators=(",", ":")))
    c23 = run.deploy("cover2023", "desk", COVER, [desk, "LANTERN", json.dumps(pins), "CAL,ORV", "LMA5567A_2023", 30, True, 1000])
    run.step("assess-before", "desk", c23, "assess", [])
    run.step("read-g01", "desk", desk, "read_statement", ["LANTERN", labels["g01"]["url"]])
    run.step("assess-after", "desk", c23, "assess", [])
    run.data["views"] = {"status_CAL": S.view(desk, "attribution_status", ["LANTERN", "CAL", 0]),
                         "statuses": S.view(desk, "attribution_statuses", ["LANTERN", 0]),
                         "status_issued_CAL": S.view(desk, "attribution_status_issued", ["LANTERN", "CAL", "2026-11-12"]),
                         "statuses_issued": S.view(desk, "attribution_statuses_issued", ["LANTERN", "2026-11-12"]),
                         "cover_preview_now": S.view(c23, "preview", [0]), "cover_status": S.view(c23, "status", []),
                         "registry_sha256_matches": stored.get("sha256") == pins["registry_sha256"]}
    run.data["finished"] = utc()
    run.flush()


def fresh(tag):
    """The fresh held-out set (eval/fresh/, frozen in eval/fresh/FROZEN.json before this run): run once."""
    real(tag, "fresh", ("eval/fresh/registry.json", "eval/fresh/incidents.json", "eval/fresh/set.json"))


def main():
    {"real": real, "story": story, "try": try_contract, "bigcover": bigcover, "fresh": fresh}[sys.argv[1]](sys.argv[2])


if __name__ == "__main__":
    main()
