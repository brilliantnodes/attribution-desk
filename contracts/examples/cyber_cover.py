# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
"""ParametricCyberCover: an example consumer of Attribution Desk (deterministic, no model calls). Research only: not
insurance and not legal advice. No money moves: the point is the call pattern a cover, a prediction market or a
sanctions-trigger contract can copy. It never decides cover: its outcomes are PAUSED and NOT_PAUSED, with a reason.

A cover for one incident pauses when the government of a state where the insured's affected computers sit has
officially attributed the incident to a state, under a policy profile chosen at deployment:

  * LMA5567A_2023 (the default; the Lloyd's-compliant 2023 wording, LMA5564A to LMA5567A, 18 Jan 2023). The insurer's
    burden of proof is unchanged and official attribution by the government of the state where the affected computer
    system sits "may" be considered as evidence. There is no pending period and no time rule. This example pauses
    while such an attribution (to a state, or to a group the government says a state directs or controls) is on
    record, so that the parties can consider it (the pause is the example's design choice; the clause has none).
    Otherwise it is NOT_PAUSED: the exclusion is not triggered by this record, and the insurer may still prove it on
    other evidence.
  * LMA5567_2021 (optional; the earlier 25 Nov 2021 wording, LMA5567 War, Cyber War and Cyber Operation Exclusion
    No. 4, withdrawn by the LMA in January 2023; similar logic survives in some insurers' own 2023 clauses).
    Attribution by the location state's government ("or those acting on its behalf") is the primary factor; while it
    is pending no loss is paid; if that government takes an unreasonable time (here: reasonable_days after the
    incident was first seen, the example's own number), does not or cannot attribute, the insurer must prove
    attribution. The cover pauses on an attribution (PRIMARY_FACTOR), pauses while every location state is silent
    within reasonable_days (PENDING; PENDING_CONTESTED when a location state's own statements disagree), and is
    otherwise NOT_PAUSED (INSURER_MUST_PROVE, which is not the policy paying).
    It pauses during the pending period without checking whether the insurer relies on a reasonable inference.

The cover never decides who attacked and never decides that the exclusion applies: "major detrimental impact", war,
bystanding assets and every other limb of the clause are outside it. Every call first checks the desk's registry hash
and the incident's creator and config hash pinned at deployment. A real consumer would also wait for a recorded
statement to be final before acting on it.

Brilliant Nodes, December 2026. Test GEN only. Fictional incident in the demo.
"""
from genlayer import *

import json

PROFILES = ("LMA5567A_2023", "LMA5567_2021")
STATE_LIKE = ("ATTRIBUTED_TO_STATE", "ATTRIBUTED_TO_STATE_DIRECTED_GROUP")
MAX_LOG = 500


def _minute(stamp) -> int:
    s = str(stamp).strip().replace("Z", "+00:00")
    head = s.split(".")[0].split("+")[0]
    date, _t, clock = head.partition("T")
    y, mo, d = (int(x) for x in date.split("-"))
    parts = (clock or "00:00:00").split(":")
    y2 = y - (1 if mo <= 2 else 0)
    era = (y2 if y2 >= 0 else y2 - 399) // 400
    yoe = y2 - era * 400
    doy = (153 * (mo + (-3 if mo > 2 else 9)) + 2) // 5 + d - 1
    days = era * 146097 + yoe * 365 + yoe // 4 - yoe // 100 + doy - 719468
    return days * 1440 + int(parts[0]) * 60 + int(parts[1])


def _addr_ok(v) -> bool:
    return isinstance(v, str) and len(v) == 42 and v.startswith("0x") and all(c in "0123456789abcdefABCDEF" for c in v[2:]) and v[2:].strip("0") != ""


def _hex64(v) -> bool:
    return isinstance(v, str) and len(v) == 64 and all(c in "0123456789abcdef" for c in v)


def decide(profile: str, statuses: dict, first_seen_day: int, today: int, reasonable_days: int, accept_described: bool) -> dict:
    """The cover's decision from the desk's per-state statuses (pure; tested directly)."""
    counted = {}
    for st, s in statuses.items():
        if s["status"] in STATE_LIKE and (accept_described or s.get("match") == "NAMED"):
            counted[st] = s
    if counted:
        st = sorted(counted)[0]
        s = counted[st]
        reason = "STATE_ATTRIBUTION_ON_RECORD" if profile == "LMA5567A_2023" else "PRIMARY_FACTOR"
        return {"decision": "PAUSED", "reason": reason, "by": st, "attributed_state": s["attributed_state"],
                "words": f"the government of {s['state_name']} says: {s['attributed_state_name']}"}
    # a location state whose statements disagree (CONTESTED) has spoken, but no attribution of its is in force (steward
    # simulation 2, 18 Dec 2026: the words must not say it is silent)
    contested = sorted(st for st, s in statuses.items() if s["status"] == "CONTESTED")
    names = ", ".join(statuses[st].get("state_name", st) for st in contested)
    if profile == "LMA5567A_2023":
        return {"decision": "NOT_PAUSED", "reason": "NO_STATE_ATTRIBUTION_ON_RECORD", "by": "", "attributed_state": "",
                "words": ("the statements of " + names + " disagree, so none of its attributions is in force; " if contested else "")
                         + "no attribution to a state on record from a government where the computers sit: the exclusion is not "
                         "triggered by this record; the insurer may still prove it on other evidence"}
    # a location state is silent if it has no statement or only a described attribution the cover does not accept; one
    # whose statements disagree is treated like it until they settle (amendment 4: a page read two ways puts no
    # attribution in force), within the same reasonable time
    silent = all(s["status"] in ("NO_STATEMENT", "CONTESTED") or s["status"] in STATE_LIKE for s in statuses.values())
    if silent and today - first_seen_day < reasonable_days:
        left = reasonable_days - (today - first_seen_day)
        if contested:
            return {"decision": "PAUSED", "reason": "PENDING_CONTESTED", "by": "", "attributed_state": "",
                    "words": f"the statements of {names} disagree, so no attribution is in force yet; {left} days left of the reasonable time"}
        return {"decision": "PAUSED", "reason": "PENDING", "by": "", "attributed_state": "",
                "words": f"no location state has spoken; {left} days left of the reasonable time"}
    return {"decision": "NOT_PAUSED", "reason": "INSURER_MUST_PROVE", "by": "", "attributed_state": "",
            "words": ("the reasonable time has passed" + (" while the statements of " + names + " disagree" if contested else "")
                      + " or every location state has spoken without attributing to a state") if silent
            else "a location state has spoken without attributing to a state"}


class ParametricCyberCover(gl.Contract):
    desk: Address
    incident_id: str
    pins: str
    owner: str
    location_states: str
    profile: str
    reasonable_days: u32
    accept_described: bool
    limit: u256
    last: str
    log: DynArray[str]

    def __init__(self, desk: str, incident_id: str, pins_json: str, location_states: str, profile: str, reasonable_days: int,
                 accept_described: bool, limit: int):
        if not _addr_ok(desk):
            raise gl.vm.UserError("desk must be a contract address")
        if not isinstance(incident_id, str) or not 2 <= len(incident_id) <= 32:
            raise gl.vm.UserError("incident_id is the desk's incident id")
        try:
            pins = json.loads(pins_json)
        except Exception:
            pins = None
        if not isinstance(pins, dict) or set(pins) != {"creator", "config_sha256", "registry_sha256"} or not _addr_ok(pins["creator"]) \
                or not _hex64(pins["config_sha256"]) or not _hex64(pins["registry_sha256"]):
            raise gl.vm.UserError("pins_json is {creator, config_sha256, registry_sha256} from get_incident and get_registry")
        locs = [x.strip() for x in location_states.split(",") if x.strip()] if isinstance(location_states, str) else []
        if not 1 <= len(locs) <= 12 or len(set(locs)) != len(locs):
            raise gl.vm.UserError("location_states lists 1 to 12 government codes where the insured's affected computers sit")
        if profile not in PROFILES:
            raise gl.vm.UserError("profile is LMA5567A_2023 (default wording) or LMA5567_2021 (earlier wording)")
        if isinstance(reasonable_days, bool) or not isinstance(reasonable_days, int) or not 1 <= reasonable_days <= 730:
            raise gl.vm.UserError("reasonable_days is 1 to 730 (used by the 2021 profile only)")
        if not isinstance(accept_described, bool):
            raise gl.vm.UserError("accept_described is true or false")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 0 < limit < 10**30:
            raise gl.vm.UserError("limit is a positive whole number (bookkeeping only; no money moves)")
        self.desk = Address(desk)
        self.incident_id = incident_id
        self.pins = json.dumps(pins, sort_keys=True)
        self.owner = gl.message.sender_address.as_hex.lower()
        self.location_states = ",".join(locs)
        self.profile = profile
        self.reasonable_days = u32(reasonable_days)
        self.accept_described = accept_described
        self.limit = u256(limit)
        self.last = ""

    def _check_pins(self, d) -> dict:
        pins = json.loads(self.pins)
        inc = d.get_incident(self.incident_id)
        if not isinstance(inc, dict) or str(inc.get("creator", "")).lower() != pins["creator"].lower() or inc.get("config_sha256") != pins["config_sha256"]:
            raise gl.vm.UserError("the incident is not the pinned one")
        if d.totals().get("registry_sha256") != pins["registry_sha256"]:
            raise gl.vm.UserError("the desk's registry is not the pinned one")
        locs = self.location_states.split(",")
        if any(x not in inc["config"]["location_states"] for x in locs):
            raise gl.vm.UserError("a cover location is not among the incident's location states")
        return inc

    def _decide(self, as_of: int, now: int) -> dict:
        d = gl.get_contract_at(self.desk).view()
        inc = self._check_pins(d)
        statuses = {st: d.attribution_status(self.incident_id, st, as_of) for st in self.location_states.split(",")}
        today = (as_of if as_of else now) // 1440
        out = decide(self.profile, statuses, int(inc["config"]["first_seen_day"]), today, int(self.reasonable_days), bool(self.accept_described))
        out.update({"profile": self.profile, "as_of": as_of, "limit": int(self.limit),
                    "statuses": {st: {"status": s["status"], "attributed_state": s["attributed_state"], "statement_date": s["statement_date"],
                                      "seq": s["seq"]} for st, s in statuses.items()}})
        return out

    @gl.public.write
    def assess(self) -> dict:
        """Ask the desk now (as_of 0) and keep the decision; a change is logged."""
        now = _minute(gl.message_raw["datetime"])
        out = self._decide(0, now)
        prev = json.loads(self.last) if self.last else {}
        if prev.get("decision") != out["decision"] or prev.get("reason") != out["reason"]:
            if len(self.log) < MAX_LOG:
                self.log.append(json.dumps({"at": now, "from": prev.get("reason", ""), "to": out["reason"], "decision": out["decision"]}))
        out["log_full"] = len(self.log) >= MAX_LOG  # the log keeps the first MAX_LOG changes only
        out["assessed_at"] = now
        self.last = json.dumps(out, sort_keys=True)
        return out

    @gl.public.view
    def preview(self, as_of: int) -> dict:
        """The decision the cover would take on the desk as it stood at UTC minute as_of (0 = now)."""
        if isinstance(as_of, bool) or not isinstance(as_of, int) or as_of < 0:
            raise gl.vm.UserError("as_of is a UTC minute, or 0 for now")
        return self._decide(as_of, _minute(gl.message_raw["datetime"]))

    @gl.public.view
    def status(self) -> dict:
        return {"last": json.loads(self.last) if self.last else None, "profile": self.profile, "location_states": self.location_states.split(","),
                "reasonable_days": int(self.reasonable_days), "accept_described": bool(self.accept_described), "incident": self.incident_id,
                "desk": self.desk.as_hex, "pins": json.loads(self.pins), "owner": self.owner}

    @gl.public.view
    def get_log(self) -> list:
        return [json.loads(x) for x in self.log]
