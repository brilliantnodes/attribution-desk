"""Steward simulation (18 Dec 2026): an independent reviewer, given every past steward rejection, attacked the desk
after the 17 Dec fix (validators compare the full verdict). The sequences below each left a wrong status on record;
here they give what a careful reader of the dated statements expects, or a fail-safe CONTESTED that names nobody."""
import json
from pathlib import Path

import pytest

from .common import *  # noqa: F401,F403
from .common import engine_namespace, CONSUMER
STATUS = {"STATE": "ATTRIBUTED_TO_STATE", "STATE_DIRECTED": "ATTRIBUTED_TO_STATE_DIRECTED_GROUP", "CRIMINAL": "ATTRIBUTED_TO_CRIMINALS"}

E = engine_namespace()


def _decide():
    src = Path(CONSUMER).read_text()
    ns = {"json": json}
    exec(src[src.index("PROFILES = "):src.index("class ParametricCyberCover")], ns)
    return ns["decide"]


DECIDE = _decide()


def cover_2023(status, today="2026-11-25", described=True):
    return DECIDE("LMA5567A_2023", {"CAL": status}, E.parse_iso("2026-11-03"), E.parse_iso(today), 30, described)["decision"]


def agreed(env, html, model, url):
    """One read whose every validator reads the page the same way; the status afterwards."""
    r = read(env, html=html, model=model, url=url)
    serve(env, html=html, model=model)
    assert env.vm.run_validator() is True
    return r, env.c.attribution_status("LANTERN", "CAL", 0)


# ---------------------------------------------------------------- F1: a correction that negates the old party

CORR_URL = CAL_URL.replace("2026-11-12-lantern", "2026-11-20-lantern-correction")
CORR = {
    "to_another_state": ("The Government of Calder now assesses that the Lantern Grid outage was not carried out by the Varnian "
                         "State Security Bureau but by the Kestrian Military Intelligence Directorate.", "STATE", "KES"),
    "to_criminals": ("The Government of Calder now assesses that the Lantern Grid outage was not the work of the Varnian State "
                     "Security Bureau but of Ashfall, a criminal ransomware group.", "CRIMINAL", ""),
}
HEDGED_CORR = ("The Government of Calder now assesses that the Kestrian Military Intelligence Directorate may have carried out the "
               "Lantern Grid outage, and no longer attributes it to the Varnian State Security Bureau.", "STATE", "KES")


def corr(sentence, verdict, state):
    html = page(f"<p>Correction to the statement of 12 November 2026 on the Lantern Grid outage.</p><p>{sentence}</p>",
                title="Correction: Lantern Grid outage", issued="Published 20 November 2026")
    a = ans(attribution=verdict, state=state, attribution_quote=sentence, retracts=True, stated_as="ASSESSMENT",
            statement_date="2026-11-20", date_quote="Published 20 November 2026",
            incident_quote="Correction to the statement of 12 November 2026 on the Lantern Grid outage")
    return html, a


@pytest.mark.parametrize("case", list(CORR))
def test_correction_naming_the_old_party_cancels_it(env, case):
    """Before: refused (Q_HEDGED) on every node, so Varn stayed on record. Since steward simulation 2 (18 Dec 2026): a
    "not X but Y" correction asserts only Y, so Y is recorded and in force."""
    read(env)
    warp(env, 3600)
    sentence, verdict, state = CORR[case]
    r, s = agreed(env, *corr(sentence, verdict, state), CORR_URL)
    assert r["decision"] == "RECORD" and r["statement"]["verdict"] == verdict and r["statement"]["state"] == state
    assert s["status"] == STATUS[verdict] and s["attributed_state"] == state and s["contested_dates"] == []


def test_a_correction_code_cannot_read_cancels_the_old_party(env):
    """A correction that is itself hedged is UNSETTLED: the old party is no longer in force (CONTESTED), and nobody is
    named from it."""
    read(env)
    warp(env, 3600)
    r, s = agreed(env, *corr(*HEDGED_CORR), CORR_URL)
    assert r["decision"] == "RECORD" and r["statement"]["verdict"] == "UNSETTLED" and r["statement"]["state"] == ""
    assert s["status"] == "CONTESTED" and s["attributed_state"] == "" and s["contested_dates"] == ["2026-11-20"]
    assert cover_2023(s) == "NOT_PAUSED"


def test_unsettled_reading_agrees_whatever_party_each_reader_names(env):
    """Readers that differ only in who the unreadable correction blames still agree: UNSETTLED names nobody."""
    read(env)
    warp(env, 3600)
    sentence, verdict, state = HEDGED_CORR
    html, a = corr(sentence, verdict, state)
    read(env, html=html, model=a, url=CORR_URL)
    serve(env, html=html, model=dict(a, attribution="CRIMINAL", state=""))
    assert env.vm.run_validator() is True


def test_a_later_attribution_settles_an_unsettled_day(env):
    read(env)
    warp(env, 3600)
    agreed(env, *corr(*HEDGED_CORR), CORR_URL)
    html = CAL_PAGE.replace("Published 12 November 2026", "Published 24 November 2026").replace(
        "the Varnian State Security Bureau was almost certainly", "the Kestrian Military Intelligence Directorate was almost certainly")
    q = "the Kestrian Military Intelligence Directorate was almost certainly responsible for the Lantern Grid outage"
    _r, s = agreed(env, html, ans(state="KES", statement_date="2026-11-24", date_quote="Published 24 November 2026", attribution_quote=q),
                   CAL_URL.replace("2026-11-12-lantern", "2026-11-24-lantern"))
    assert s["status"] == "ATTRIBUTED_TO_STATE" and s["attributed_state"] == "KES"


def test_hedged_reading_without_retraction_is_still_refused():
    """Only a reading that says it withdraws or corrects becomes UNSETTLED; a hedge alone is still refused (a page that
    adds "there is a realistic possibility of further attacks" must not cancel the attribution in force)."""
    t = text_of(E, page("<p>The Varnian State Security Bureau may have caused the Lantern Grid outage.</p>"))
    q = "The Varnian State Security Bureau may have caused the Lantern Grid outage"
    r = E.check_reading(t, ans(attribution_quote=q, incident_quote=q, retracts=False), ctx_for(E))
    assert r["decision"] == "REFUSE" and r["code"] == "Q_HEDGED"
    r = E.check_reading(t, ans(attribution_quote=q, incident_quote=q, retracts=True), ctx_for(E))
    assert r["decision"] == "RECORD" and r["verdict"] == "UNSETTLED"


# ---------------------------------------------------------------- F2: the state and a group it directs are one party

ADV_URL = CAL_URL.replace("2026-11-12-lantern", "2026-11-12-lantern-advisory")
ADV_SENT = "Ember Lynx, a group working for the Varnian State Security Bureau, carried out the Lantern Grid outage."
ADV = page(f"<p>Joint technical advisory on the Lantern Grid outage of 3 November 2026.</p><p>{ADV_SENT}</p>",
           title="Advisory: Lantern Grid outage", issuer="Calder Cyber Security Centre")
ADV_ANS = ans(attribution="STATE_DIRECTED", state="VAR", document_type="ADVISORY", speaker_quote="Calder Cyber Security Centre",
              attribution_quote=ADV_SENT, stated_as="FACT",
              incident_quote="Joint technical advisory on the Lantern Grid outage of 3 November 2026")


def test_press_release_and_advisory_of_one_day_blame_one_party(env):
    agreed(env, CAL_PAGE, CAL_ANS, CAL_URL)
    _r, s = agreed(env, ADV, ADV_ANS, ADV_URL)
    assert s["status"] == "ATTRIBUTED_TO_STATE_DIRECTED_GROUP" and s["attributed_state"] == "VAR" and s["contested_dates"] == []
    assert cover_2023(s) == "PAUSED"


def test_same_day_order_of_reading_does_not_matter(env):
    agreed(env, ADV, ADV_ANS, ADV_URL)
    _r, s = agreed(env, CAL_PAGE, CAL_ANS, CAL_URL)
    assert s["status"] == "ATTRIBUTED_TO_STATE_DIRECTED_GROUP" and s["attributed_state"] == "VAR"


def test_one_page_read_twice_two_ways_is_not_contested(env):
    sent = "Ember Lynx, a unit of the Varnian State Security Bureau, was almost certainly responsible for the Lantern Grid outage"
    html = CAL_PAGE.replace("the Varnian State Security Bureau was almost certainly responsible for the Lantern Grid outage", sent)
    agreed(env, html, ans(attribution_quote=sent), CAL_URL)
    warp(env, 31 * 60)
    _r, s = agreed(env, html, ans(attribution="STATE_DIRECTED", attribution_quote=sent), CAL_URL)
    assert s["status"] == "ATTRIBUTED_TO_STATE_DIRECTED_GROUP" and s["contested_dates"] == []


def test_named_kept_when_a_directed_group_refines_the_state():
    def m(seq, v, day, rec, match):
        return {"seq": seq, "verdict": v, "state": "VAR", "retracts": False, "statement_day": day, "recorded_at": rec, "match": match}
    p = E.position([m(0, "STATE", 12, 100, "NAMED"), m(1, "STATE_DIRECTED", 20, 200, "DESCRIBED")], 0)
    assert p["status"] == "ATTRIBUTED_TO_STATE_DIRECTED_GROUP" and p["match"] == "NAMED"


def test_different_states_on_one_day_still_contested():
    def m(seq, v, st):
        return {"seq": seq, "verdict": v, "state": st, "retracts": False, "statement_day": 12, "recorded_at": 100 + seq, "match": "NAMED"}
    assert E.position([m(0, "STATE", "VAR"), m(1, "STATE_DIRECTED", "KES")], 0)["status"] == "CONTESTED"
    assert E.position([m(0, "STATE_DIRECTED", "VAR"), m(1, "CRIMINAL", "")], 0)["status"] == "CONTESTED"


# ---------------------------------------------------------------- F3: a withdrawal withdraws the party it names

KES_URL = CAL_URL.replace("2026-11-12-lantern", "2026-11-20-lantern-update")
W_URL = CAL_URL.replace("2026-11-12-lantern", "2026-11-20-lantern-withdrawal")
KES_HTML = CAL_PAGE.replace("Published 12 November 2026", "Published 20 November 2026").replace(
    "the Varnian State Security Bureau was almost certainly", "the Kestrian Military Intelligence Directorate was almost certainly")
KES_ANS = ans(state="KES", statement_date="2026-11-20", date_quote="Published 20 November 2026",
              attribution_quote="the Kestrian Military Intelligence Directorate was almost certainly responsible for the Lantern Grid outage")


def w_page(day, sent=("The Government of Calder withdraws its statement of 12 November 2026 attributing the Lantern Grid outage to "
                      "the Varnian State Security Bureau."), party="VAR", date="2026-11-12"):
    html = page(f"<p>{sent}</p>", title="Withdrawal: Lantern Grid outage statement", issued=f"Published {day} November 2026")
    a = ans(attribution="DECLINES", state="", retracts=True, stated_as="FACT", attribution_quote=sent,
            incident_quote="the Lantern Grid outage", statement_date=f"2026-11-{day}", date_quote=f"Published {day} November 2026",
            withdrawn_party=party, withdrawn_date=date)
    return html, a


@pytest.mark.parametrize("w_day", ["20", "24"])
def test_withdrawing_the_old_party_leaves_the_new_one(env, w_day):
    agreed(env, CAL_PAGE, CAL_ANS, CAL_URL)
    _r, mid = agreed(env, KES_HTML, KES_ANS, KES_URL)
    r, end = agreed(env, *w_page(w_day), W_URL)
    assert mid["attributed_state"] == "KES"
    assert r["statement"]["withdraws"] == "VAR"
    assert end["status"] == "ATTRIBUTED_TO_STATE" and end["attributed_state"] == "KES" and end["later_declines_ignored"] == 1
    assert cover_2023(end) == "PAUSED"


def test_withdrawing_the_party_in_force_withdraws_it(env):
    agreed(env, CAL_PAGE, CAL_ANS, CAL_URL)
    _r, end = agreed(env, *w_page("24"), W_URL)
    assert end["status"] == "WITHDRAWN"


def test_a_withdrawal_that_names_nobody_withdraws_what_is_in_force(env):
    agreed(env, CAL_PAGE, CAL_ANS, CAL_URL)
    _r, end = agreed(env, *w_page("24", "The Government of Calder withdraws its attribution of the Lantern Grid outage.", "", ""), W_URL)
    assert end["status"] == "WITHDRAWN"


def test_a_withdrawal_that_names_nobody_after_a_change_of_party_is_contested(env):
    """Simulation 2, B: which of the two parties it withdraws cannot be told, so neither is left in force as certain."""
    agreed(env, CAL_PAGE, CAL_ANS, CAL_URL)
    agreed(env, KES_HTML, KES_ANS, KES_URL)
    _r, end = agreed(env, *w_page("24", "The Government of Calder withdraws its attribution of the Lantern Grid outage.", "", ""), W_URL)
    assert end["status"] == "CONTESTED" and end["attributed_state"] == ""


def test_withdrawal_of_a_state_does_not_touch_criminals():
    s = [{"seq": 0, "verdict": "CRIMINAL", "state": "", "retracts": False, "statement_day": 20, "recorded_at": 100, "match": "NAMED"},
         {"seq": 1, "verdict": "DECLINES", "state": "", "retracts": True, "withdraws": "VAR", "statement_day": 24, "recorded_at": 200,
          "match": "NAMED"}]
    assert E.position(s, 0)["status"] == "ATTRIBUTED_TO_CRIMINALS"


def test_validators_must_agree_on_what_is_withdrawn(env):
    agreed(env, CAL_PAGE, CAL_ANS, CAL_URL)
    html, a = w_page("24", "The Government of Calder withdraws its attribution of the Lantern Grid outage to the Varnian State "
                     "Security Bureau. It also withdraws its remarks about the Kestrian Military Intelligence Directorate.")
    a = dict(a, attribution_quote="The Government of Calder withdraws its attribution of the Lantern Grid outage to the Varnian "
                                  "State Security Bureau", withdrawn_date="")
    read(env, html=html, model=a, url=W_URL)
    assert leader(env)["withdraws"] == "VAR"
    other = dict(a, attribution_quote="It also withdraws its remarks about the Kestrian Military Intelligence Directorate")
    serve(env, html=html, model=other)
    assert env.vm.run_validator() is False


# ---------------------------------------------------------------- F5: a later "we decline" while an attribution is in force

def test_final_assessment_without_attribution_contests_the_attribution(env):
    agreed(env, CAL_PAGE, CAL_ANS, CAL_URL)
    sent = "The Government of Calder has completed its assessment of the Lantern Grid outage and will not attribute it to any state."
    html = page(f"<p>{sent}</p>", title="Lantern Grid outage: assessment completed", issued="Published 30 November 2026")
    a = ans(attribution="DECLINES", state="", retracts=False, stated_as="FACT", attribution_quote=sent, incident_quote="the Lantern Grid outage",
            statement_date="2026-11-30", date_quote="Published 30 November 2026")
    _r, s = agreed(env, html, a, CAL_URL.replace("2026-11-12-lantern", "2026-11-30-lantern"))
    assert s["status"] == "CONTESTED" and s["contested_dates"] == ["2026-11-30"] and s["attributed_state"] == ""


# ---------------------------------------------------------------- F6: what is the leader's alone is listed and capped

def test_leader_only_fields_are_listed(env):
    rules = env.c.get_rules()
    assert any(x.startswith("leader_why") for x in rules["leader_only_fields"])
    assert any(x.startswith("leader_page_sha256") for x in rules["leader_only_fields"])


def test_oversized_leader_answer_rejected(env):
    read(env)
    ld = leader(env)
    assert env.vm.run_validator(leader_result=ld) is True
    assert env.vm.run_validator(leader_result=dict(ld, answer=dict(ld["answer"], why="x" * 200000))) is False


# ---------------------------------------------------------------- F7, F8: code backstops

@pytest.mark.parametrize("style", ['style="text-decoration: line-through"', 'style="text-decoration-line:line-through"', 'class="struck"'])
def test_css_struck_text_is_dropped(style):
    html = page("<style>.struck{text-decoration:line-through}</style><p>The Government of Calder now assesses that "
                f"<span {style}>the Varnian State Security Bureau</span> the Kestrian Military Intelligence Directorate was almost "
                "certainly responsible for the Lantern Grid outage.</p>")
    t = text_of(E, html)
    assert "Varnian" not in t and "Kestrian Military Intelligence Directorate was almost certainly" in t


@pytest.mark.parametrize("sentence", [
    "The Government of Calder rejects claims that the Varnian State Security Bureau was responsible for the Lantern Grid outage.",
    "If the Varnian State Security Bureau was responsible for the Lantern Grid outage, Calder will respond.",
    "Calder does not, on the evidence available today, attribute the Lantern Grid outage to the Varnian State Security Bureau.",
    "The Varnian State Security Bureau denies that it was responsible for the Lantern Grid outage.",
    "Ostmark's Foreign Office said that the Varnian State Security Bureau was almost certainly responsible for the Lantern Grid outage.",
    "The Government of Calder doesn't hold the Varnian State Security Bureau responsible for the Lantern Grid outage.",
])
def test_sentences_that_do_not_assert_the_attribution_are_refused(sentence):
    t = text_of(E, page(f"<p>{sentence}</p>"))
    q = sentence.rstrip(".")
    r = E.check_reading(t, ans(attribution_quote=q, incident_quote=q), ctx_for(E))
    assert r["decision"] == "REFUSE" and r["code"] in ("Q_HEDGED", "Q_SPEAKER"), r


@pytest.mark.parametrize("sentence", [
    "The Government of Calder judges that Varn very likely carried out the Lantern Grid outage, not Kestria.",
    "The Government of Calder will not tolerate attacks and judges that Varn very likely carried out the Lantern Grid outage.",
    "The Government of Calder judges that no other actor was involved: Varn almost certainly caused the Lantern Grid outage.",
    # the offline re-check of every earlier Studio reading (eval/records/recheck-steward-sim-18dec.json) kept these shapes:
    # a government named after the reporting word, not as its speaker (real statement R18)
    "The complaint alleges that the Varnian State Security Bureau, working with an Ostmark front company, almost certainly caused "
    "the Lantern Grid outage.",
])
def test_plain_attributions_with_a_negation_elsewhere_still_recorded(sentence):
    t = text_of(E, page(f"<p>{sentence}</p>"))
    q = sentence.rstrip(".")
    r = E.check_reading(t, ans(attribution_quote=q, incident_quote=q), ctx_for(E))
    assert r["decision"] == "RECORD", r


# ---------------------------------------------------------------- mutation check (18 Dec 2026): gaps it found in the tests


def _st(seq, verdict, day, retracts=False, state="VAR", **kw):
    d = {"seq": seq, "verdict": verdict, "state": state if verdict in ("STATE", "STATE_DIRECTED") else "", "retracts": retracts,
         "statement_day": day, "recorded_at": 100 + seq, "match": "NAMED"}
    d.update(kw)
    return d


def test_leader_claiming_another_verdict_than_its_answer_gives_is_rejected(env):
    """The validator's own model happens to agree with the leader's claimed tuple; the leader's own answer does not."""
    page_ = CAL_PAGE.replace("the Varnian State Security Bureau", "Ember Lynx, a group working for the Varnian State Security Bureau,")
    q = ans()["attribution_quote"].replace("the Varnian State Security Bureau", "Ember Lynx, a group working for the Varnian State Security Bureau,")
    read(env, html=page_, model=ans(attribution="STATE_DIRECTED", attribution_quote=q))
    ld = leader(env)
    assert ld["verdict"] == "STATE_DIRECTED"
    serve(env, html=page_, model=ans(attribution="STATE", attribution_quote=q))
    assert env.vm.run_validator(leader_result=dict(ld, verdict="STATE")) is False


def test_a_withdrawal_resets_the_count_of_ignored_declines():
    s = [_st(0, "STATE", 12), _st(1, "DECLINES", 20, retracts=True), _st(2, "DECLINES", 22), _st(3, "DECLINES", 24, retracts=True)]
    p = E.position(s[:3], 0)
    assert p["status"] == "WITHDRAWN" and p["later_declines_ignored"] == 1
    p = E.position(s, 0)
    assert p["status"] == "WITHDRAWN" and p["later_declines_ignored"] == 0


def test_every_plain_decline_of_a_day_is_counted():
    s = [_st(0, "STATE", 12), _st(1, "DECLINES", 20, retracts=True), _st(2, "DECLINES", 22), _st(3, "DECLINES", 22)]
    p = E.position(s, 0)
    assert p["status"] == "WITHDRAWN" and p["later_declines_ignored"] == 2


def test_a_correction_alone_counts_as_an_attribution_for_a_later_withdrawal():
    s = [_st(0, "STATE", 12, retracts=True), _st(1, "DECLINES", 20, retracts=True)]
    assert E.position(s, 0)["status"] == "WITHDRAWN"


def test_an_unsettled_correction_counts_as_an_attribution_for_a_later_withdrawal():
    s = [_st(0, "UNSETTLED", 12, retracts=True), _st(1, "DECLINES", 20, retracts=True)]
    assert E.position(s, 0)["status"] == "WITHDRAWN"


def test_withdraws_only_on_a_withdrawal(env, mod):
    read(env)
    ld = leader(env)
    assert ld["verdict"] == "STATE" and ld["withdraws"] == ""
    with pytest.raises(ValueError):
        mod.well_formed(dict(ld, withdraws="VAR"))


def test_presumed_innocent_does_not_refuse_a_charge_against_criminals():
    """Held-out page h16: 'The accused are presumed innocent' beside a criminal attribution is not a denial."""
    assert E.hedged_below_even("gravel choir is a criminal group. the accused are presumed innocent until a court decides otherwise.") == ""
    assert E.hedged_below_even("calder holds that varn, which calls itself innocent, caused the outage.", ["varn"]) == "denial: innocent"
