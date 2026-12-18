"""The contract: registry and incident configuration, the official-source check on the URL, spam bounds, the record,
duplicates, the per-state status views with as-of, the timeline, check_preview and get_rules."""
import copy

import pytest

from .common import *  # noqa: F401,F403


# ---------------------------------------------------------------- registry (constructor)

def bad_reg(**kw):
    r = copy.deepcopy(REGISTRY)
    for k, v in kw.items():
        if v is None:
            r.pop(k, None)
        else:
            r[k] = v
    return json.dumps(r)


def gov(**kw):
    g = copy.deepcopy(REGISTRY["governments"]["CAL"])
    g.update(kw)
    return g


@pytest.mark.parametrize("raw,msg", [
    ("not json", "JSON object"), ("[]", "JSON object"), (bad_reg(extra=1), "JSON object"), (bad_reg(name="x"), "registry name"),
    (bad_reg(governments={}), "governments must map"), (bad_reg(governments=[1]), "governments must map"),
    (bad_reg(governments={"c": gov()}), "a code is"), (bad_reg(governments={"TOOLONGCODE": gov()}), "a code is"),
    (bad_reg(governments={"CAL": dict(gov(), extra=1)}), "entry is"), (bad_reg(governments={"CAL": gov(name="x")}), "name must be"),
    (bad_reg(governments={"CAL": gov(names=[])}), "names must list"), (bad_reg(governments={"CAL": gov(names=["The Government"])}), "too generic"),
    (bad_reg(governments={"CAL": gov(names=["x" * 81])}), "names must list"), (bad_reg(governments={"CAL": gov(names=["Calder"] * 17)}), "names must list"),
    (bad_reg(governments={"CAL": gov(scale="NATO")}), "scale is"), (bad_reg(governments={"CAL": gov(sources=[])}), "sources must list"),
    (bad_reg(governments={"CAL": gov(sources=["http://x.example.com/"])}), "https"),
    (bad_reg(governments={"CAL": gov(sources=["https://x.example.com/a"])}), "end with /"),
    (bad_reg(governments={"CAL": gov(sources=["https://localhost/a/"])}), "public host"),
    (bad_reg(governments={"CAL": gov(sources=[{"prefix": "https://x.example.com/a/", "fetch": "telepathy"}])}), "fetch is"),
    (bad_reg(governments={"CAL": gov(), "OST": gov(name="Ostmark", sources=[SITE + "gov/calder/sub/"])}), "overlaps"),
    (bad_reg(governments={"CAL": gov(), "OST": gov(name="Ostmark", sources=[SITE + "gov/"])}), "overlaps"),
    (bad_reg(states={"CAL": {"name": "Dup", "names": ["Dup"]}}), "new code"), (bad_reg(states={"VAR": {"name": "Varn"}}), "names must list"),
    (bad_reg(states={"VAR": {"name": "Republic of Varn", "names": ["Varn"], "x": 1}}), "entry is"),
    (bad_reg(states={f"S{i:02d}": {"name": f"State {i}", "names": [f"State {i}"]} for i in range(46)}), "at most"),
    (bad_reg(note="x" * 301), "note must be"),
])
def test_registry_refused(direct_vm, direct_deploy, raw, msg):
    direct_vm.warp(DEPLOY)
    with direct_vm.expect_revert(msg):
        direct_deploy(CONTRACT, raw)


def test_registry_stored_with_hash(env):
    reg = env.c.get_registry()
    assert set(reg["governments"]) == {"CAL", "OST", "LUM"} and set(reg["states"]) == {"CAL", "OST", "LUM", "VAR", "KES"}
    assert reg["governments"]["CAL"]["sources"][0] == {"host": "brilliantnodes.github.io", "path": "/attribution-desk/gov/calder/", "fetch": "get"}
    assert len(reg["sha256"]) == 64 and env.c.totals()["registry_sha256"] == reg["sha256"]


def test_sibling_prefixes_do_not_overlap(direct_vm, direct_deploy):
    direct_vm.warp(DEPLOY)
    direct_deploy(CONTRACT, bad_reg(governments={"CAL": gov(), "OST": gov(name="Ostmark", sources=[SITE + "gov/calder-x/"])}))


# ---------------------------------------------------------------- incidents

@pytest.mark.parametrize("cid,cfg,msg", [
    ("x", inc_json(), "incident id"), ("bad id", inc_json(), "incident id"), ("A" * 33, inc_json(), "incident id"),
    ("NEW", "nope", "JSON object"), ("NEW", inc_json(extra=1), "JSON object"), ("NEW", inc_json(name="x"), "name must be"),
    ("NEW", inc_json(names=["Ransomware"]), "too generic"), ("NEW", inc_json(names=[]), "names must list"),
    ("NEW", inc_json(names=["Lantern"] * 9), "names must list"), ("NEW", inc_json(first_seen="2026-13-01"), "first_seen"),
    ("NEW", inc_json(first_seen="2026-12-02"), "first_seen"), ("NEW", inc_json(location_states=[]), "location_states"),
    ("NEW", inc_json(location_states=["VAR"]), "location_states"), ("NEW", inc_json(location_states=["CAL", "CAL"]), "location_states"),
    ("NEW", inc_json(description="<b>x</b>"), "description"), ("NEW", inc_json(description="x" * 241), "description"),
    ("NEW", inc_json(note="x" * 201), "note"), ("LANTERN", inc_json(), "taken"),
])
def test_incident_refused(env, cid, cfg, msg):
    with env.vm.expect_revert(msg):
        env.c.create_incident(cid, cfg)


def test_incident_stored_and_frozen(env):
    i = env.c.get_incident("LANTERN")
    assert i["config"]["first_seen_day"] == 20760 and i["config"]["location_states"] == ["CAL", "OST"]
    assert len(i["config_sha256"]) == 64 and i["recorded_statements"] == 0 and i["creator"].startswith("0x")
    assert env.c.list_incidents() == ["LANTERN"]
    nm = json.loads(inc_json())
    nm.pop("names")
    env.c.create_incident("N2", json.dumps(nm))
    assert env.c.get_incident("N2")["config"]["names"] == ["Lantern Grid outage"]
    with env.vm.expect_revert("no such incident"):
        env.c.get_incident("NOPE")


def test_first_seen_today_allowed(env):
    env.c.create_incident("TODAY", inc_json(first_seen="2026-12-01"))


def test_creator_cap(env):
    for i in range(19):
        env.c.create_incident(f"I{i}", inc_json())
    with env.vm.expect_revert("at most 20"):
        env.c.create_incident("I99", inc_json())


# ---------------------------------------------------------------- reading: URL and bounds

@pytest.mark.parametrize("url,msg", [
    ("http://brilliantnodes.github.io/attribution-desk/gov/calder/x.html", "https"),
    (SITE + "gov/calder/x.html?y=1", "query"), (SITE + "gov/calder/../ostmark/x.html", "dot segments"),
    (SITE + "gov/calderx/x.html", "official source"), (SITE + "lookalike/calder-gov/x.html", "official source"),
    ("https://calder.example.com/gov/calder/x.html", "official source"),
    ("https://evil-brilliantnodes.github.io/attribution-desk/gov/calder/x.html", "official source"), ("https://brilliantnodes.github.io.evil.example/x", "official source"),
])
def test_url_refused(env, url, msg):
    with env.vm.expect_revert(msg):
        env.c.read_statement("LANTERN", url)


def test_unknown_incident_refused(env):
    with env.vm.expect_revert("no such incident"):
        env.c.read_statement("NOPE", CAL_URL)


def test_cooldown_per_incident_and_url(env):
    read(env)
    serve(env)
    with env.vm.expect_revert("less than 30 minutes"):
        env.c.read_statement("LANTERN", CAL_URL)
    warp(env, 29 * 60)
    with env.vm.expect_revert("less than 30 minutes"):
        env.c.read_statement("LANTERN", CAL_URL)
    warp(env, 60)
    r = env.c.read_statement("LANTERN", CAL_URL)
    assert r["code"] == "N_DUPLICATE"


def test_government_comes_from_the_url(env):
    ost_page = CAL_PAGE.replace("Calder Ministry of Foreign Affairs", "Ostmark Foreign Office").replace("Government of Calder", "Government of Ostmark")
    r = read(env, html=ost_page, model=ans(speakers=["OST"], speaker_quote="Ostmark Foreign Office"), url=OST_URL)
    assert r["decision"] == "RECORD" and r["statement"]["gov"] == "OST"
    assert r["statement"]["likelihood"] == {"term": "ALMOST_CERTAIN", "scale": "ICD203", "band": [95, 99], "band_text": "95% to 99%"}
    # a page under Calder's prefix whose speaker is Ostmark is refused
    r2 = read(env, html=ost_page, model=ans(speakers=["OST"], speaker_quote="Ostmark Foreign Office"), url=CAL_URL)
    assert r2["code"] == "Q_SPEAKER"


def test_statement_record_fields(env):
    r = read(env)
    s = r["statement"]
    assert s["seq"] == 0 and s["incident"] == "LANTERN" and s["url"] == CAL_URL and s["statement_date"] == "2026-11-12"
    assert s["location_state"] is True and s["doc_type"] == "STATEMENT" and s["read"] == 0 and len(s["leader_page_sha256"]) == 64
    assert s["leader_quotes"]["attribution"].startswith("the Varnian") and s["leader_why"]
    assert s["canonical"] == ["CAL", "STATE", "VAR", "NAMED", "ALMOST_CERTAIN", "NONE", "ASSESSMENT", False, 20769, "STATEMENT", "", 0]
    assert s["recorded_at"] == minute(DEPLOY) and s["by"].startswith("0x")
    assert env.c.get_reads(0, 5)[0]["statement"] == 0 and env.c.get_incident("LANTERN")["recorded_statements"] == 1


def test_refusal_logged_not_stored_as_statement(env):
    r = read(env, model=ans(incident_match="CAMPAIGN"))
    assert r["decision"] == "REFUSE" and r["statement"] is None and r["stored"] is True
    assert env.c.totals()["statements"] == 0 and env.c.get_reads(0, 5)[0]["code"] == "M_NOT_ABOUT"
    assert env.c.get_incident("LANTERN")["refused_reads"] == 1
    assert env.c.attribution_status("LANTERN", "CAL", 0)["status"] == "NO_STATEMENT"


def test_refusals_beyond_hourly_allowance_counted_not_stored(env):
    for i in range(21):
        r = read(env, model=ans(incident_match="CAMPAIGN"), url=CAL_URL.replace(".html", f"-{i}.html"))
    assert r["stored"] is False and r["read"] == -1
    assert env.c.totals()["reads"] == 20 and env.c.get_incident("LANTERN")["refused_reads"] == 21
    warp(env, 3600)
    assert read(env, model=ans(incident_match="CAMPAIGN"), url=CAL_URL.replace(".html", "-x.html"))["stored"] is True


def test_duplicate_same_url_same_reading(env):
    read(env)
    warp(env, 31 * 60)
    r = read(env)
    assert r["code"] == "N_DUPLICATE" and r["layer"] == "record" and env.c.totals()["statements"] == 1
    # the same page read later with a different reading (the page changed) is a new statement
    warp(env, 31 * 60)
    r2 = read(env, html=CAL_PAGE.replace("almost certainly", "highly likely"),
              model=ans(attribution_quote="the Varnian State Security Bureau was highly likely responsible for the Lantern Grid outage"))
    assert r2["decision"] == "RECORD" and r2["statement"]["likelihood"]["term"] == "HIGHLY_LIKELY"
    # the same reading from another address of the same government is a duplicate too (amendment 3)
    r3 = read(env, url=CAL_URL.replace(".html", "-copy.html"))
    assert r3["code"] == "N_DUPLICATE" and env.c.totals()["statements"] == 2


def test_statement_cap_per_government_spares_withdrawals(env, mod):
    """Amendment 3: at most MAX_STATEMENTS_PER_GOV statements per incident and government, checked after the reading;
    a withdrawal is recorded whatever the count, so a full record can never block it."""
    mod.MAX_STATEMENTS_PER_GOV = 1
    try:
        read(env)
        crim = page("<p>The Lantern Grid outage was the work of Copper Wolf, a criminal gang.</p>", issued="Published 20 November 2026")
        a = ans(attribution="CRIMINAL", state="", attribution_quote="The Lantern Grid outage was the work of Copper Wolf",
                incident_quote="The Lantern Grid outage was the work of Copper Wolf", stated_as="FACT", statement_date="2026-11-20",
                date_quote="Published 20 November 2026")
        r = read(env, html=crim, model=a, url=CAL_URL.replace(".html", "-2.html"))
        assert r["decision"] == "REFUSE" and r["code"] == "N_CAP" and r["layer"] == "record"
        w = page("<p>The Government of Calder withdraws its attribution of the Lantern Grid outage.</p>", issued="Published 2 December 2026")
        wa = ans(attribution="DECLINES", state="", attribution_quote="The Government of Calder withdraws its attribution of the Lantern Grid outage",
                 incident_quote="withdraws its attribution of the Lantern Grid outage", stated_as="FACT", retracts=True,
                 statement_date="2026-12-02", date_quote="Published 2 December 2026")
        warp(env, 86400)
        assert read(env, html=w, model=wa, url=CAL_URL.replace(".html", "-w.html"))["decision"] == "RECORD"
        assert env.c.attribution_status("LANTERN", "CAL", 0)["status"] == "WITHDRAWN"
        # other governments have their own allowance
        lum = CAL_PAGE.replace("Calder Ministry of Foreign Affairs", "Lumen Isles Cyber Directorate").replace("Government of Calder", "Lumen Isles")
        assert read(env, html=lum, model=ans(speakers=["LUM"], speaker_quote="Lumen Isles Cyber Directorate"), url=LUM_URL)["decision"] == "RECORD"
    finally:
        mod.MAX_STATEMENTS_PER_GOV = 50


# ---------------------------------------------------------------- the views

def test_status_as_of_and_supersession(env):
    t0 = minute(DEPLOY)
    read(env)                                                    # CAL: STATE VAR, issued 12 Nov
    warp(env, 3600)
    crim = page("<p>The Lantern Grid outage was the work of Copper Wolf, a criminal gang.</p>", issued="Published 20 November 2026")
    a = ans(attribution="CRIMINAL", state="", attribution_quote="The Lantern Grid outage was the work of Copper Wolf",
            incident_quote="The Lantern Grid outage was the work of Copper Wolf", stated_as="FACT", statement_date="2026-11-20",
            date_quote="Published 20 November 2026")
    read(env, html=crim, model=a, url=CAL_URL.replace(".html", "-b.html"))
    assert env.c.attribution_status("LANTERN", "CAL", t0)["status"] == "ATTRIBUTED_TO_STATE"
    s = env.c.attribution_status("LANTERN", "CAL", 0)
    assert s["status"] == "ATTRIBUTED_TO_CRIMINALS" and s["attributed_state"] == "" and s["statement_date"] == "2026-11-20"
    assert s["days_after_first_seen"] == 17 and s["statements_known"] == 2 and s["seq"] == 1
    assert env.c.attribution_status("LANTERN", "CAL", t0 - 1)["status"] == "NO_STATEMENT"
    # an older statement read later does not override the newer one
    warp(env, 3600)
    old = page("<p>The Government of Calder judges that Kestria was responsible for the Lantern Grid outage.</p>", issued="Published 5 November 2026")
    a2 = ans(state="KES", attribution_quote="the Government of Calder judges that Kestria was responsible for the Lantern Grid outage",
             incident_quote="Kestria was responsible for the Lantern Grid outage", stated_as="ASSESSMENT", statement_date="2026-11-05",
             date_quote="Published 5 November 2026")
    assert read(env, html=old, model=a2, url=CAL_URL.replace(".html", "-c.html"))["decision"] == "RECORD"
    assert env.c.attribution_status("LANTERN", "CAL", 0)["status"] == "ATTRIBUTED_TO_CRIMINALS"
    tl = env.c.timeline("LANTERN")
    assert [x["statement_date"] for x in tl] == ["2026-11-05", "2026-11-12", "2026-11-20"]


def test_status_fields_and_names(env):
    read(env)
    s = env.c.attribution_status("LANTERN", "CAL", 0)
    assert s["state_name"] == "Republic of Calder" and s["attributed_state_name"] == "Republic of Varn" and s["url"] == CAL_URL
    assert s["confidence"] == "NONE" and s["stated_as"] == "ASSESSMENT" and s["match"] == "NAMED" and s["recorded_at"] == minute(DEPLOY)
    empty = env.c.attribution_status("LANTERN", "LUM", 0)
    assert empty["status"] == "NO_STATEMENT" and empty["location_state"] is False and empty["seq"] == -1 and empty["url"] == ""
    with env.vm.expect_revert("state is the code"):
        env.c.attribution_status("LANTERN", "VAR", 0)
    with env.vm.expect_revert("as_of"):
        env.c.attribution_status("LANTERN", "CAL", -1)
    with env.vm.expect_revert("as_of"):
        env.c.attribution_status("LANTERN", "CAL", True)


def test_statuses_per_location_state_and_others(env):
    read(env)
    lum_page = CAL_PAGE.replace("Calder Ministry of Foreign Affairs", "Lumen Isles Cyber Directorate").replace("Government of Calder", "Lumen Isles")
    read(env, html=lum_page, model=ans(speakers=["LUM"], speaker_quote="Lumen Isles Cyber Directorate"), url=LUM_URL)
    ss = env.c.attribution_statuses("LANTERN", 0)
    assert set(ss["location_states"]) == {"CAL", "OST"} and set(ss["other_governments"]) == {"LUM"}
    assert ss["location_states"]["CAL"]["status"] == "ATTRIBUTED_TO_STATE" and ss["location_states"]["OST"]["status"] == "NO_STATEMENT"
    assert ss["other_governments"]["LUM"]["location_state"] is False
    assert ss["other_governments"]["LUM"]["likelihood"]["band"] == []   # the Lumen Isles use no published scale
    assert env.c.timeline("LANTERN")[1]["location_state"] is False


def test_withdrawal_end_to_end(env):
    read(env)
    warp(env, 3600)
    w = page("<p>The Government of Calder withdraws its attribution of the Lantern Grid outage.</p>", issued="Published 2 December 2026")
    a = ans(attribution="DECLINES", state="", attribution_quote="The Government of Calder withdraws its attribution of the Lantern Grid outage",
            incident_quote="withdraws its attribution of the Lantern Grid outage", stated_as="FACT", retracts=True, statement_date="2026-12-02",
            date_quote="Published 2 December 2026")
    warp(env, 86400)
    assert read(env, html=w, model=a, url=CAL_URL.replace(".html", "-w.html"))["decision"] == "RECORD"
    assert env.c.attribution_status("LANTERN", "CAL", 0)["status"] == "WITHDRAWN"


def test_check_preview(env):
    r = env.c.check_preview("LANTERN", "CAL", text_of(engine_namespace(), CAL_PAGE), json.dumps(CAL_ANS), "2026-12-01")
    assert r["decision"] == "RECORD" and r["likelihood"]["term"] == "ALMOST_CERTAIN"
    assert env.c.check_preview("LANTERN", "CAL", CAL_PAGE, json.dumps(CAL_ANS), "2026-11-11")["code"] == "W_FUTURE"
    assert env.c.check_preview("LANTERN", "CAL", CAL_PAGE, json.dumps(CAL_ANS), "bad")["decision"] == "RECORD"  # today = clock
    assert env.c.check_preview("LANTERN", "CAL", CAL_PAGE, "not json", "2026-12-01")["code"] == "S_SHAPE"
    with env.vm.expect_revert("gov is the code"):
        env.c.check_preview("LANTERN", "VAR", CAL_PAGE, "{}", "2026-12-01")


def test_rules_and_totals(env):
    r = env.c.get_rules()
    assert r["consensus"] == "exact" and "never decides" in r["scope"].lower().replace("never decides who", "never decides")
    assert r["scales"]["PHIA"]["HIGHLY_LIKELY"] == [80, 90] and "MODERATE" in [x[1] for x in r["confidence_words"]]
    assert env.c.totals()["incidents"] == 1 and env.c.totals()["clock"] == "2026-12-01T08:00Z"
    with env.vm.expect_revert("count 1 to 50"):
        env.c.get_reads(0, 51)


def test_clock_never_goes_back(env):
    warp(env, 3600)
    env.c.create_incident("LATER", inc_json())
    env.vm.warp(DEPLOY)
    env.c.create_incident("EARLIER", inc_json())
    assert env.c.totals()["clock"] == "2026-12-01T09:00Z"


def test_too_long_page_refused_whole(env, mod):
    r = read(env, html=CAL_PAGE.replace("We will respond", "x " * 46000 + "We will respond"))
    assert r["decision"] == "REFUSE" and r["code"] == "F_TOO_LONG"


def test_fetch_failure_and_empty_page_refused(env):
    serve(env, status=404)
    assert env.c.read_statement("LANTERN", CAL_URL)["code"] == "F_FETCH"
    assert read(env, html="<html><body><script>x</script></body></html>", url=CAL_URL.replace(".html", "-e.html"))["code"] == "F_EMPTY"
