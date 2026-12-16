"""End to end through the desk and the example cover: the cases an independent check found after the steward
review of 16 Dec 2026 (a withdrawal after a contested day and a plain decline; a named incident taken back by an
agreeing statement that only describes it, by reading order or by a later date)."""
from .common import *  # noqa: F401,F403
from .test_consumer import make, desk_read, on_desk  # noqa: E402
from .test_amendment3 import WITHDRAW_PAGE, wans  # noqa: E402

DESC_BODY = ("<p>The attack on our national power-grid operator on 3 November 2026 was serious.</p>"
             "<p>The Government of Calder judges that the Republic of Varn carried out the attack on the grid operator.</p>")


def described(day_iso, day_text):
    html = page(DESC_BODY, issued=f"Published {day_text}")
    model = ans(incident_match="DESCRIBED", incident_quote="The attack on our national power-grid operator on 3 November 2026",
                attribution_quote="the Republic of Varn carried out the attack on the grid operator", stated_as="ASSESSMENT",
                statement_date=day_iso, date_quote=f"Published {day_text}")
    return html, model


def test_consumer_described_reaffirmation_keeps_the_pause(direct_vm, direct_deploy):
    w = make(direct_vm, direct_deploy, described=False)
    desk_read(w)                                                    # 12 Nov, NAMED, STATE VAR
    a = w.cover.assess()
    html, model = described("2026-11-20", "20 November 2026")
    r = desk_read(w, html=html, model=model, url=CAL_URL.replace(".html", "-d.html"))
    s = on_desk(w, lambda: w.desk.attribution_status("LANTERN", "CAL", 0))
    b = w.cover.assess()
    assert a["decision"] == "PAUSED"
    assert b["decision"] == "PAUSED" and s["match"] == "NAMED"


def test_consumer_same_day_named_described_order(direct_vm, direct_deploy):
    out = {}
    for order in ("named_first", "described_first"):
        w = make(direct_vm, direct_deploy, described=False)
        html, model = described("2026-11-12", "12 November 2026")
        if order == "named_first":
            desk_read(w)
            desk_read(w, html=html, model=model, url=CAL_URL.replace(".html", "-d.html"))
        else:
            desk_read(w, html=html, model=model, url=CAL_URL.replace(".html", "-d.html"))
            desk_read(w)
        s = on_desk(w, lambda: w.desk.attribution_status("LANTERN", "CAL", 0))
        out[order] = (s["status"], s["match"], w.cover.assess()["decision"])
    assert out["named_first"] == out["described_first"] == ("ATTRIBUTED_TO_STATE", "NAMED", "PAUSED")


def test_desk_contested_decline_then_withdrawal(env):
    read(env)                                                       # 12 Nov STATE VAR
    warp(env, 1860)
    assert read(env, model=ans(attribution="CRIMINAL", state=""))["decision"] == "RECORD"   # same page read two ways: CONTESTED
    warp(env, 1860)
    dq = "The Government of Calder will not attribute the Lantern Grid outage"
    dec = page(f"<p>{dq}.</p>", issued="Published 20 November 2026")
    r = read(env, html=dec, model=ans(attribution="DECLINES", state="", attribution_quote=dq, incident_quote=dq, stated_as="FACT",
                                      statement_date="2026-11-20", date_quote="Published 20 November 2026"), url=CAL_URL.replace(".html", "-x.html"))
    assert r["decision"] == "RECORD", r
    s1 = env.c.attribution_status("LANTERN", "CAL", 0)
    warp(env, 1860)
    r = read(env, html=WITHDRAW_PAGE, model=wans(), url=CAL_URL.replace(".html", "-w.html"))
    assert r["decision"] == "RECORD", r
    s2 = env.c.attribution_status("LANTERN", "CAL", 0)
    assert s1["status"] == "DECLINED" and s2["status"] == "WITHDRAWN"
