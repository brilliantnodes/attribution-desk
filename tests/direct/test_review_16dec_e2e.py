"""End to end through the desk and the example cover (2023 profile, NAMED only): the steward's two withdrawals, and
the second independent check's reaffirming page beside a same-day decline (16 Dec 2026)."""
from .common import *  # noqa: F401,F403
from .test_consumer import make, desk_read, on_desk
from .test_amendment3 import WITHDRAW_PAGE, wans

DQ = "The Government of Calder will not attribute the Lantern Grid outage"


def decline(day_iso, day_text, tag):
    html = page(f"<p>{DQ}.</p>", issued=f"Published {day_text}")
    model = ans(attribution="DECLINES", state="", attribution_quote=DQ, incident_quote=DQ, stated_as="FACT",
                statement_date=day_iso, date_quote=f"Published {day_text}")
    return dict(html=html, model=model, url=CAL_URL.replace(".html", f"-{tag}.html"))


def reaffirm(day_iso, day_text, tag):
    body = ("<p>The Government of Calder reaffirms that the Varnian State Security Bureau was almost certainly responsible "
            "for the Lantern Grid outage.</p>")
    html = page(body, issued=f"Published {day_text}")
    q = "the Varnian State Security Bureau was almost certainly responsible for the Lantern Grid outage"
    model = ans(statement_date=day_iso, date_quote=f"Published {day_text}", attribution_quote=q, incident_quote="the Lantern Grid outage")
    return dict(html=html, model=model, url=CAL_URL.replace(".html", f"-{tag}.html"))


def withdraw(day_iso, day_text, tag):
    html = WITHDRAW_PAGE.replace("Published 30 November 2026", f"Published {day_text}")
    return dict(html=html, model=wans(statement_date=day_iso, date_quote=f"Published {day_text}"), url=CAL_URL.replace(".html", f"-{tag}.html"))


def run_steps(direct_vm, direct_deploy, steps, profile="LMA5567A_2023"):
    w = make(direct_vm, direct_deploy, profile=profile, locs="CAL", described=False)
    out = []
    for st_ in steps:
        w.desk_env.now += 1860
        w.vm.warp(iso_ts(w.desk_env.now))
        r = desk_read(w, **st_) if st_ else desk_read(w)
        assert r["decision"] == "RECORD", r
        s = on_desk(w, lambda: w.desk.attribution_status("LANTERN", "CAL", 0))
        out.append((s["status"], s["match"], s["statement_date"], s["later_declines_ignored"], w.cover.assess()["decision"]))
    return out


def test_steward_sequence(direct_vm, direct_deploy):
    o = run_steps(direct_vm, direct_deploy, [None, withdraw("2026-11-20", "20 November 2026", "w1"), withdraw("2026-11-25", "25 November 2026", "w2")])
    assert [x[0] for x in o] == ["ATTRIBUTED_TO_STATE", "WITHDRAWN", "WITHDRAWN"]


def test_reaffirm_beside_a_decline(direct_vm, direct_deploy):
    o = run_steps(direct_vm, direct_deploy, [None, decline("2026-11-20", "20 November 2026", "x1"), reaffirm("2026-11-20", "20 November 2026", "r1"),
                                       decline("2026-11-25", "25 November 2026", "x2")])
    # a "we decline" alone on a later day disagrees with the attribution in force: CONTESTED until the same day's
    # reaffirming page is read (steward simulation, 18 Dec 2026)
    assert [(x[0], x[4]) for x in o] == [("ATTRIBUTED_TO_STATE", "PAUSED"), ("CONTESTED", "NOT_PAUSED"), ("ATTRIBUTED_TO_STATE", "PAUSED"),
                                         ("CONTESTED", "NOT_PAUSED")], o


def test_without_the_reaffirmation(direct_vm, direct_deploy):
    o = run_steps(direct_vm, direct_deploy, [None, decline("2026-11-20", "20 November 2026", "x1"), decline("2026-11-25", "25 November 2026", "x2")])
    assert [(x[0], x[4]) for x in o] == [("ATTRIBUTED_TO_STATE", "PAUSED"), ("CONTESTED", "NOT_PAUSED"), ("DECLINED", "NOT_PAUSED")], o
