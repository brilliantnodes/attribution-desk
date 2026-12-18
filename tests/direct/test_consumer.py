"""Composition: ParametricCyberCover (contracts/examples/cyber_cover.py) asks Attribution Desk across contracts with
gl.get_contract_at(desk).view().attribution_status(...), under the 2023 wording (default) or the 2021 wording.

Direct mode runs one contract per VM storage; the desk and the cover each get their own storage manager, and a call
hook routes the cover's cross-contract views to the desk instance (pattern from Settlement Calendar's tests)."""
import types

import pytest

from .common import *  # noqa: F401,F403

DESK = "0x" + "de" * 20


class Hook:
    def __init__(self, desk):
        self.desk, self.calls = desk, []

    def __call__(self, vm, req):
        from genlayer.py import calldata
        if not isinstance(req, dict) or "CallContract" not in req:
            return None
        d = req["CallContract"]
        self.calls.append((d["address"].as_hex.lower(), d["calldata"]["method"]))
        if d["address"].as_hex.lower() != DESK:
            return bytes([1]) + b"no contract at that address"
        cd = d["calldata"]
        try:
            out = getattr(self.desk, cd["method"])(*cd.get("args", []))
        except Exception as e:
            return bytes([1]) + str(e).encode()
        return bytes([0]) + calldata.encode(out)


def make(direct_vm, direct_deploy, profile="LMA5567A_2023", locs="CAL,OST", days=30, described=True, pins=None, registry=None):
    from gltest.direct.vm import InmemManager
    gc0 = sys.modules.get("genlayer.gl.genvm_contracts")
    if gc0 is not None:
        setattr(gc0, "__known_contract__", None)
    w = types.SimpleNamespace()
    w.desk_env = make_env(direct_vm, direct_deploy, registry)
    w.desk_env.c.create_incident("LANTERN", inc_json())
    w.desk = w.desk_env.c
    inc = w.desk.get_incident("LANTERN")
    w.pins = pins or json.dumps({"creator": inc["creator"], "config_sha256": inc["config_sha256"], "registry_sha256": w.desk.totals()["registry_sha256"]})
    w.vm = direct_vm
    desk_storage = direct_vm._storage
    direct_vm._storage = InmemManager()
    import genlayer.gl.genvm_contracts as gc
    setattr(gc, "__known_contract__", None)
    w.cover = direct_deploy(CONSUMER, DESK, "LANTERN", w.pins, locs, profile, days, described, 1000)
    w.cover_storage, w.desk_storage = direct_vm._storage, desk_storage
    w.hook = Hook(w.desk)
    direct_vm._gl_call_hook = w.hook
    return w


def desk_read(w, **kw):
    """Record a statement on the desk (switching storage to the desk and back)."""
    w.vm._storage = w.desk_storage
    try:
        return read(w.desk_env, **kw)
    finally:
        w.vm._storage = w.cover_storage


def on_desk(w, fn):
    w.vm._storage = w.desk_storage
    try:
        return fn()
    finally:
        w.vm._storage = w.cover_storage


@pytest.fixture
def w(direct_vm, direct_deploy):
    return make(direct_vm, direct_deploy)


def test_2023_payable_then_paused_on_location_state_attribution(w):
    a = w.cover.assess()
    assert a["decision"] == "NOT_PAUSED" and a["reason"] == "NO_STATE_ATTRIBUTION_ON_RECORD"
    assert ("0x" + "de" * 20, "attribution_status") in w.hook.calls
    desk_read(w)
    b = w.cover.assess()
    assert b["decision"] == "PAUSED" and b["reason"] == "STATE_ATTRIBUTION_ON_RECORD" and b["by"] == "CAL" and b["attributed_state"] == "VAR"
    assert b["words"] == "the government of Republic of Calder says: Republic of Varn"
    assert [x["to"] for x in w.cover.get_log()] == ["NO_STATE_ATTRIBUTION_ON_RECORD", "STATE_ATTRIBUTION_ON_RECORD"]
    w.cover.assess()
    assert len(w.cover.get_log()) == 2                                   # no change, no log line
    assert w.cover.status()["last"]["decision"] == "PAUSED"


def test_preview_as_of_before_the_statement(w):
    desk_read(w)
    assert w.cover.preview(minute(DEPLOY) - 1)["decision"] == "NOT_PAUSED"
    assert w.cover.preview(0)["decision"] == "PAUSED"
    with w.vm.expect_revert("as_of"):
        w.cover.preview(-5)


def test_2023_third_country_or_criminal_does_not_pause(w):
    lum = CAL_PAGE.replace("Calder Ministry of Foreign Affairs", "Lumen Isles Cyber Directorate").replace("Government of Calder", "Lumen Isles")
    desk_read(w, html=lum, model=ans(speakers=["LUM"], speaker_quote="Lumen Isles Cyber Directorate"), url=LUM_URL)
    assert w.cover.assess()["decision"] == "NOT_PAUSED"                    # the Lumen Isles are not where the computers sit
    crim = page("<p>The Lantern Grid outage was the work of Copper Wolf, a criminal gang.</p>")
    desk_read(w, html=crim, model=ans(attribution="CRIMINAL", state="", attribution_quote="The Lantern Grid outage was the work of Copper Wolf",
                                      incident_quote="The Lantern Grid outage was the work of Copper Wolf", stated_as="FACT"))
    assert w.cover.assess()["decision"] == "NOT_PAUSED"


def test_2023_has_no_pending_period(w):
    assert w.cover.assess()["reason"] == "NO_STATE_ATTRIBUTION_ON_RECORD"


def test_described_only_when_accepted(direct_vm, direct_deploy):
    w = make(direct_vm, direct_deploy, described=False)
    body = ("<p>The attack on our national power-grid operator on 3 November 2026 was serious.</p>"
            "<p>The Government of Calder judges that the Republic of Varn carried out the attack on the grid operator.</p>")
    desk_read(w, html=page(body), model=ans(incident_match="DESCRIBED", incident_quote="The attack on our national power-grid operator on 3 November 2026",
                                           attribution_quote="the Republic of Varn carried out the attack on the grid operator", stated_as="ASSESSMENT"))
    assert w.cover.assess()["decision"] == "NOT_PAUSED"
    desk_read(w, url=CAL_URL.replace(".html", "-n.html"))
    assert w.cover.assess()["decision"] == "PAUSED"


def test_2021_pending_then_insurer_must_prove(direct_vm, direct_deploy):
    w = make(direct_vm, direct_deploy, profile="LMA5567_2021", days=60)   # first seen 3 Nov; 1 Dec is day 28
    a = w.cover.assess()
    assert a["decision"] == "PAUSED" and a["reason"] == "PENDING" and "32 days left" in a["words"]
    w.vm.warp(iso_ts(ts("2027-01-01T08:00:00.000000Z")))                 # day 59
    assert w.cover.assess()["reason"] == "PENDING"
    w.vm.warp(iso_ts(ts("2027-01-02T08:00:00.000000Z")))                 # day 60: the reasonable time has passed
    b = w.cover.assess()
    assert b["decision"] == "NOT_PAUSED" and b["reason"] == "INSURER_MUST_PROVE" and "passed" in b["words"]


def test_2021_attribution_and_declines(direct_vm, direct_deploy):
    w = make(direct_vm, direct_deploy, profile="LMA5567_2021", days=60)
    dec = page("<p>The Government of Calder will not attribute the Lantern Grid outage.</p>")
    desk_read(w, html=dec, model=ans(attribution="DECLINES", state="", attribution_quote="The Government of Calder will not attribute the Lantern Grid outage",
                                     incident_quote="will not attribute the Lantern Grid outage", stated_as="FACT"))
    r = w.cover.assess()
    assert r["decision"] == "NOT_PAUSED" and r["reason"] == "INSURER_MUST_PROVE" and "spoken" in r["words"]
    later = CAL_PAGE.replace("Published 12 November 2026", "Published 20 November 2026")
    desk_read(w, html=later, model=ans(statement_date="2026-11-20", date_quote="Published 20 November 2026"), url=CAL_URL.replace(".html", "-2.html"))
    assert w.cover.assess()["reason"] == "PRIMARY_FACTOR"


def test_pins_checked(direct_vm, direct_deploy):
    bad = json.dumps({"creator": "0x" + "11" * 20, "config_sha256": "a" * 64, "registry_sha256": "b" * 64})
    w = make(direct_vm, direct_deploy, pins=bad)
    with w.vm.expect_revert("not the pinned one"):
        w.cover.assess()


def test_registry_pin_checked(direct_vm, direct_deploy):
    w0 = make(direct_vm, direct_deploy)
    p = json.loads(w0.pins)
    p["registry_sha256"] = "c" * 64
    w = make(direct_vm, direct_deploy, pins=json.dumps(p))
    with w.vm.expect_revert("registry is not the pinned one"):
        w.cover.assess()


def test_location_must_be_incident_location(direct_vm, direct_deploy):
    w = make(direct_vm, direct_deploy, locs="CAL,LUM")
    with w.vm.expect_revert("not among the incident's location states"):
        w.cover.assess()


@pytest.mark.parametrize("args,msg", [
    (("0x" + "00" * 20, "LANTERN", None, "CAL", "LMA5567A_2023", 30, True, 1), "desk must be"),
    ((DESK, "L", None, "CAL", "LMA5567A_2023", 30, True, 1), "incident_id"),
    ((DESK, "LANTERN", "{}", "CAL", "LMA5567A_2023", 30, True, 1), "pins_json"),
    ((DESK, "LANTERN", None, "", "LMA5567A_2023", 30, True, 1), "location_states"),
    ((DESK, "LANTERN", None, "CAL,CAL", "LMA5567A_2023", 30, True, 1), "location_states"),
    ((DESK, "LANTERN", None, "CAL", "LMA5566", 30, True, 1), "profile"),
    ((DESK, "LANTERN", None, "CAL", "LMA5567_2021", 0, True, 1), "reasonable_days"),
    ((DESK, "LANTERN", None, "CAL", "LMA5567_2021", 731, True, 1), "reasonable_days"),
    ((DESK, "LANTERN", None, "CAL", "LMA5567A_2023", 30, "yes", 1), "accept_described"),
    ((DESK, "LANTERN", None, "CAL", "LMA5567A_2023", 30, True, 0), "limit"),
])
def test_constructor_refusals(direct_vm, direct_deploy, args, msg):
    direct_vm.warp(DEPLOY)
    good = json.dumps({"creator": "0x" + "11" * 20, "config_sha256": "a" * 64, "registry_sha256": "b" * 64})
    a = list(args)
    if a[2] is None:
        a[2] = good
    with direct_vm.expect_revert(msg):
        direct_deploy(CONSUMER, *a)


def test_decide_pure():
    import importlib.util
    src = Path(CONSUMER).read_text().replace("from genlayer import *", "")
    ns = {}
    exec(compile(src.split("class ParametricCyberCover")[0], "cover", "exec"), ns)
    d = ns["decide"]
    st = lambda s, m="NAMED": {"status": s, "match": m, "state_name": "X", "attributed_state": "VAR" if "STATE" in s else "", "attributed_state_name": "Varn"}
    assert d("LMA5567A_2023", {"CAL": st("ATTRIBUTED_TO_STATE_DIRECTED_GROUP")}, 0, 5, 30, True)["decision"] == "PAUSED"
    assert d("LMA5567A_2023", {"CAL": st("WITHDRAWN")}, 0, 5, 30, True)["decision"] == "NOT_PAUSED"
    assert d("LMA5567_2021", {"CAL": st("NO_STATEMENT"), "OST": st("NO_STATEMENT")}, 0, 29, 30, True)["reason"] == "PENDING"
    assert d("LMA5567_2021", {"CAL": st("NO_STATEMENT"), "OST": st("ATTRIBUTED_TO_CRIMINALS")}, 0, 5, 30, True)["reason"] == "INSURER_MUST_PROVE"
    assert d("LMA5567_2021", {"CAL": st("ATTRIBUTED_TO_STATE", "DESCRIBED")}, 0, 5, 30, False)["reason"] == "PENDING"
    two = d("LMA5567A_2023", {"OST": st("ATTRIBUTED_TO_STATE"), "CAL": st("ATTRIBUTED_TO_STATE")}, 0, 5, 30, True)
    assert two["by"] == "CAL"


def big_registry() -> str:
    """The demo registry with 21 more governments (24 in all, the most a registry may list), so the stored registry string is well over 4.4 KB (the length past
    which Studio corrupted a second read of one string in one call; amendment 2 reads it once per call)."""
    r = copy.deepcopy(REGISTRY)
    for k in range(21):
        code = "G" + chr(65 + k) + "X"
        r["governments"][code] = {"name": f"Commonwealth of Example {k}", "names": [f"Commonwealth of Example {k}", f"Example {k} National Cyber Office",
                                  f"Example {k} Ministry of Foreign Affairs"], "scale": "PHIA" if k % 2 else "ICD203",
                                  "sources": [{"prefix": SITE + f"gov/example{k}/", "fetch": "get"}]}
    return json.dumps(r)


def test_cover_against_registry_over_4_4_kb(direct_vm, direct_deploy):
    w = make(direct_vm, direct_deploy, registry=big_registry())
    stored = on_desk(w, lambda: w.desk.get_registry())
    stored.pop("sha256")
    assert len(json.dumps(stored)) > 6000
    w.vm.warp("2026-12-01T09:00:00Z")
    assert w.cover.assess()["decision"] == "NOT_PAUSED"
    desk_read(w)
    assert w.cover.assess()["decision"] == "PAUSED"
    assert on_desk(w, lambda: w.desk.attribution_status("LANTERN", "CAL", 0))["status"] == "ATTRIBUTED_TO_STATE"
    assert on_desk(w, lambda: w.desk.attribution_statuses("LANTERN", 0))["location_states"]["OST"]["status"] == "NO_STATEMENT"


def test_not_paused_words_and_log_full(w):
    a = w.cover.assess()
    assert "not triggered by this record" in a["words"] and "the insurer may still prove it on other evidence" in a["words"]
    assert a["log_full"] is False
    mod = sys.modules[type(object.__getattribute__(w.cover, "_instance")).__module__]
    keep = mod.MAX_LOG
    mod.MAX_LOG = 1
    try:
        desk_read(w)
        b = w.cover.assess()
        assert b["decision"] == "PAUSED" and b["log_full"] is True
        assert [x["to"] for x in w.cover.get_log()] == ["NO_STATE_ATTRIBUTION_ON_RECORD"]   # the change after the cap is not logged
        assert json.loads(w.cover.status()["last"] if isinstance(w.cover.status()["last"], str) else json.dumps(w.cover.status()["last"]))["log_full"] is True
    finally:
        mod.MAX_LOG = keep


def test_contested_location_state_does_not_pause(direct_vm, direct_deploy):
    """Amendment 4: a page read two ways puts no attribution in force; under the 2021 profile the state is pending as if
    silent, with its own reason (steward simulation 2, 18 Dec 2026: it has spoken, so the words must not say it has not)."""
    for profile, want in (("LMA5567A_2023", ("NOT_PAUSED", "NO_STATE_ATTRIBUTION_ON_RECORD")), ("LMA5567_2021", ("PAUSED", "PENDING_CONTESTED"))):
        w = make(direct_vm, direct_deploy, profile=profile, days=60)
        desk_read(w)
        assert w.cover.assess()["decision"] == "PAUSED"
        warp(w.desk_env, 1860)
        desk_read(w, model=ans(attribution="CRIMINAL", state=""))
        assert on_desk(w, lambda: w.desk.attribution_status("LANTERN", "CAL", 0))["status"] == "CONTESTED"
        a = w.cover.assess()
        assert (a["decision"], a["reason"]) == want, (profile, a)
