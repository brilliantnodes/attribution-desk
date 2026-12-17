"""Portal steward, 17 Dec 2026: on the first read of a statement blaming a state-directed group, a validator whose own
model read STATE_DIRECTED accepted a leader's STATE for the same state (amendment 1 compared only the class), so the
desk could record ATTRIBUTED_TO_STATE instead of ATTRIBUTED_TO_STATE_DIRECTED_GROUP. A record now needs the leader's
whole reading, the verdict and the document type included, to equal each validator's own reading. Agreed same-day
statements that blame one state, some as the state and some as a group it directs, give
ATTRIBUTED_TO_STATE_OR_STATE_DIRECTED_GROUP (the independent check of the fix showed that treating them as CONTESTED
let one agreed re-read un-pause the example cover, although both readings blame the same state)."""
import copy

import pytest

from .common import *  # noqa: F401,F403

# a statement that blames a group the state directs
DIR_PAGE = page("<p>The Calder Cyber Security Centre has completed its investigation into the Lantern Grid outage of 3 November 2026.</p>"
                "<p>The Government of Calder assesses that Ember Fox, a group operating at the direction of the Varnian State Security "
                "Bureau, was almost certainly responsible for the Lantern Grid outage.</p>")
DIR_Q = "Ember Fox, a group operating at the direction of the Varnian State Security Bureau, was almost certainly responsible"
DIR_ANS = ans(attribution="STATE_DIRECTED", attribution_quote=DIR_Q, why="Calder blames a group directed by Varn's bureau.")


def first(env, model):
    r = read(env, html=DIR_PAGE, model=model)
    return r, leader(env)


def test_steward_case_validator_reading_state_directed_rejects_a_state_leader(env):
    r, _ld = first(env, ans(attribution="STATE", attribution_quote=DIR_Q))       # the leader says "a state"
    assert r["decision"] == "RECORD" and r["statement"]["verdict"] == "STATE"
    serve(env, html=DIR_PAGE, model=DIR_ANS)                                     # this validator's own model: a directed group
    assert env.vm.run_validator() is False


def test_the_other_way_round_rejects_too(env):
    first(env, DIR_ANS)
    serve(env, html=DIR_PAGE, model=ans(attribution="STATE", attribution_quote=DIR_Q))
    assert env.vm.run_validator() is False


def test_agreeing_on_state_directed_records_the_directed_group(env):
    r, _ld = first(env, DIR_ANS)
    serve(env, html=DIR_PAGE, model=ans(attribution="STATE_DIRECTED", attribution_quote="Ember Fox, a group operating at the direction "
                                        "of the Varnian State Security Bureau", why="other words"))
    assert env.vm.run_validator() is True
    assert r["statement"]["canonical"][1] == "STATE_DIRECTED"
    assert env.c.attribution_status("LANTERN", "CAL", 0)["status"] == "ATTRIBUTED_TO_STATE_DIRECTED_GROUP"


@pytest.mark.parametrize("doc", ["ADVISORY", "LEGAL", "OTHER"])
def test_document_type_is_compared(env, doc):
    first(env, DIR_ANS)
    serve(env, html=DIR_PAGE, model=ans(attribution="STATE_DIRECTED", attribution_quote=DIR_Q, document_type=doc))
    assert env.vm.run_validator() is False


@pytest.mark.parametrize("field,value", [("verdict", "STATE"), ("doc_type", "ADVISORY")])
def test_leader_claiming_another_sub_type_or_document_type_is_rejected(env, field, value):
    _r, ld = first(env, DIR_ANS)
    bad = copy.deepcopy(ld)
    bad[field] = value
    assert env.vm.run_validator(leader_result=bad) is False


def test_every_stored_reading_field_is_compared(E):
    """Each field the record keeps from a reading is either in the canonical tuple or follows from it."""
    t = text_of(E, DIR_PAGE)
    r = E.check_reading(t, DIR_ANS, ctx_for(E))
    assert r["decision"] == "RECORD"
    c = E.canonical(r)
    assert c == ("RECORD", r["gov"], r["verdict"], r["state"], r["match"], r["likelihood"]["term"], r["confidence"], r["stated_as"],
                 r["retracts"], r["statement_day"], r["doc_type"])
    # band, scale and band text follow from the term and the government's scale
    scale = processed_registry()["governments"]["CAL"]["scale"]
    assert r["likelihood"]["scale"] == scale and r["likelihood"]["band"] == list(E.SCALES.get(scale, {}).get(r["likelihood"]["term"], []))
    assert not hasattr(E, "VERDICT_CLASS")


def st(seq, verdict, day, at, state):
    return {"seq": seq, "verdict": verdict, "state": state, "retracts": False, "statement_day": day, "recorded_at": at, "match": "NAMED"}


SPLIT = "ATTRIBUTED_TO_STATE_OR_STATE_DIRECTED_GROUP"


@pytest.mark.parametrize("order", [("STATE", "STATE_DIRECTED"), ("STATE_DIRECTED", "STATE")])
def test_same_day_state_and_directed_group_is_a_sub_type_split_in_either_order(E, order):
    s = [st(0, order[0], 12, 100, "VAR"), st(1, order[1], 12, 200, "VAR")]
    p = E.position(s, 0)
    assert p["status"] == SPLIT and p["statement"]["seq"] == 1 and p["statement"]["state"] == "VAR"
    assert p["split_days"] == [12] and p["contested_days"] == [] and p["match"] == "NAMED"


def test_same_day_split_across_two_states_or_with_criminals_is_contested(E):
    for other in [st(1, "STATE_DIRECTED", 12, 200, "KES"), st(1, "CRIMINAL", 12, 200, "")]:
        p = E.position([st(0, "STATE", 12, 100, "VAR"), other], 0)
        assert p["status"] == "CONTESTED" and p["statement"] is None and p["contested_days"] == [12] and p["split_days"] == []
    p = E.position([st(0, "STATE", 12, 100, "VAR"), st(1, "STATE_DIRECTED", 12, 200, "VAR"), st(2, "STATE", 12, 300, "KES")], 0)
    assert p["status"] == "CONTESTED" and p["split_days"] == []


def test_a_decline_beside_a_sub_type_refinement_keeps_the_state_blamed(E):
    """Independent check, 17 Dec 2026: STATE in force, then a day with "a group Varn directs" and a "we decline"."""
    d = {"seq": 2, "verdict": "DECLINES", "state": "", "retracts": False, "statement_day": 13, "recorded_at": 300, "match": "NAMED"}
    p = E.position([st(0, "STATE", 12, 100, "VAR"), st(1, "STATE_DIRECTED", 13, 200, "VAR"), d], 0)
    assert p["status"] == SPLIT and p["split_days"] == [13] and p["contested_days"] == [] and p["later_declines_ignored"] == 1
    # the same day without the decline: a later day's refinement simply replaces
    p = E.position([st(0, "STATE", 12, 100, "VAR"), st(1, "STATE_DIRECTED", 13, 200, "VAR")], 0)
    assert p["status"] == "ATTRIBUTED_TO_STATE_DIRECTED_GROUP" and p["split_days"] == []
    # with the same sub-type as the one in force, the decline changes nothing
    p = E.position([st(0, "STATE", 12, 100, "VAR"), st(1, "STATE", 13, 200, "VAR"), d], 0)
    assert p["status"] == "ATTRIBUTED_TO_STATE" and p["statement"]["seq"] == 1 and p["split_days"] == []


def test_after_a_split_day(E):
    base = [st(0, "STATE", 12, 100, "VAR"), st(1, "STATE_DIRECTED", 12, 200, "VAR")]
    dec = {"seq": 2, "verdict": "DECLINES", "state": "", "retracts": False, "statement_day": 13, "recorded_at": 300, "match": "NAMED"}
    p = E.position(base + [dec], 0)                       # a later "we decline" leaves the split standing
    assert p["status"] == SPLIT and p["later_declines_ignored"] == 1
    p = E.position(base + [dict(dec, retracts=True)], 0)  # a withdrawal withdraws it
    assert p["status"] == "WITHDRAWN"
    p = E.position(base + [st(2, "STATE", 14, 300, "VAR")], 0)   # a later day settles it, the split day stays listed
    assert p["status"] == "ATTRIBUTED_TO_STATE" and p["split_days"] == [12]
    p = E.position(base + [st(2, "STATE", 14, 300, "KES")], 0)   # a later day blaming another state replaces it
    assert p["status"] == "ATTRIBUTED_TO_STATE" and p["statement"]["state"] == "KES"
    # a same-day "we decline" beside a later STATE KES while the split is in force: contested (who is blamed differs)
    p = E.position(base + [st(2, "STATE", 14, 300, "KES"), dict(dec, seq=3, statement_day=14, recorded_at=400)], 0)
    assert p["status"] == "CONTESTED" and p["contested_days"] == [14]
    # ... but beside STATE VAR it stays about Varn
    p = E.position(base + [st(2, "STATE", 14, 300, "VAR"), dict(dec, seq=3, statement_day=14, recorded_at=400)], 0)
    assert p["status"] == SPLIT and p["split_days"] == [12, 14]


def test_same_day_corrections_split_or_contest(E):
    c = lambda seq, v, state: dict(st(seq, v, 13, 100 + seq, state), retracts=True)  # noqa: E731
    p = E.position([st(0, "CRIMINAL", 12, 50, ""), c(1, "STATE", "VAR"), c(2, "STATE_DIRECTED", "VAR")], 0)
    assert p["status"] == SPLIT and p["split_days"] == [13] and p["statement"]["seq"] == 2
    p = E.position([st(0, "CRIMINAL", 12, 50, ""), c(1, "STATE", "VAR"), c(2, "STATE", "KES")], 0)
    assert p["status"] == "CONTESTED" and p["contested_days"] == [13]
    p = E.position([st(0, "CRIMINAL", 12, 50, ""), c(1, "STATE", "VAR"), c(2, "STATE", "VAR")], 0)
    assert p["status"] == "ATTRIBUTED_TO_STATE" and p["split_days"] == []


def test_named_carries_over_a_sub_type_refinement_of_the_same_state_only(E):
    """A later statement blaming the same state (either sub-type) that only describes the incident keeps it NAMED;
    one blaming another state does not (independent check, 17 Dec 2026)."""
    named = st(0, "STATE", 12, 100, "VAR")
    for v, state, want in [("STATE_DIRECTED", "VAR", "NAMED"), ("STATE", "VAR", "NAMED"), ("STATE", "KES", "DESCRIBED"),
                           ("STATE_DIRECTED", "KES", "DESCRIBED")]:
        later = dict(st(1, v, 13, 200, state), match="DESCRIBED")
        assert E.position([named, later], 0)["match"] == want, (v, state)
    # same for a correction
    later = dict(st(1, "STATE_DIRECTED", 13, 200, "VAR"), match="DESCRIBED", retracts=True)
    assert E.position([named, later], 0)["match"] == "NAMED"
    later = dict(st(1, "STATE_DIRECTED", 13, 200, "KES"), match="DESCRIBED", retracts=True)
    assert E.position([named, later], 0)["match"] == "DESCRIBED"
    # a later day split on sub-type, both pages only describing it: still NAMED (and not when the named one blamed another state)
    split = [dict(st(1, "STATE", 13, 200, "VAR"), match="DESCRIBED"), dict(st(2, "STATE_DIRECTED", 13, 300, "VAR"), match="DESCRIBED")]
    p = E.position([named] + split, 0)
    assert p["status"] == SPLIT and p["match"] == "NAMED"
    p = E.position([st(0, "STATE", 12, 100, "KES")] + split, 0)
    assert p["status"] == SPLIT and p["match"] == "DESCRIBED"


def test_a_later_day_directed_group_replaces_an_earlier_state_attribution(E):
    p = E.position([st(0, "STATE", 12, 100, "VAR"), st(1, "STATE_DIRECTED", 13, 200, "VAR")], 0)
    assert p["status"] == "ATTRIBUTED_TO_STATE_DIRECTED_GROUP" and p["statement"]["seq"] == 1


def test_rules_view_names_no_leader_only_fields(env):
    rules = env.c.get_rules()
    assert rules["leader_only_fields"] == []
    assert "document type" in rules["agreement"] and "verdict class" not in rules["agreement"]


@pytest.mark.parametrize("field,value,own", [
    ("verdict", "STATE_DIRECTED", DIR_ANS),
    ("doc_type", "ADVISORY", ans(attribution="STATE", attribution_quote=DIR_Q, document_type="ADVISORY")),
])
def test_leader_record_must_follow_from_its_own_answer_even_when_the_validator_agrees(env, field, value, own):
    """The leader's answer says "a state" in a statement; its result claims another verdict or document type. A validator
    whose own model agrees with the claim still rejects: the leader's own answer, checked by code, does not give it."""
    _r, ld = first(env, ans(attribution="STATE", attribution_quote=DIR_Q))
    bad = copy.deepcopy(ld)
    bad[field] = value
    serve(env, html=DIR_PAGE, model=own)
    assert env.vm.run_validator(leader_result=bad) is False


def test_duplicates_compare_the_whole_reading(env):
    """A duplicate is the same whole reading, the verdict and the document type included: the same statement read again
    is refused; read as another document type (an advisory with the same words) it is a new statement."""
    read(env, html=DIR_PAGE, model=DIR_ANS)
    assert env.c.totals()["statements"] == 1
    r = read(env, html=DIR_PAGE, model=DIR_ANS, url=CAL_URL.replace(".html", "-copy.html"))
    assert r["code"] == "N_DUPLICATE" and env.c.totals()["statements"] == 1
    r2 = read(env, html=DIR_PAGE, model=dict(DIR_ANS, document_type="ADVISORY"), url=CAL_URL.replace(".html", "-advisory.html"))
    assert r2["decision"] == "RECORD" and r2["statement"]["doc_type"] == "ADVISORY" and env.c.totals()["statements"] == 2


# ---- end to end with the example cover (independent check of the fix, 17 Dec 2026)

from .test_consumer import desk_read, make, on_desk  # noqa: E402

AS_STATE = ans(attribution="STATE", attribution_quote=DIR_Q)
COPY_URL = SITE + "gov/calder/2026-11-12-lantern-print.html"   # the same statement at another official address


def cal(w):
    return on_desk(w, lambda: w.desk.attribution_status("LANTERN", "CAL", 0))


@pytest.mark.parametrize("profile", ["LMA5567A_2023", "LMA5567_2021"])
@pytest.mark.parametrize("one,two", [(AS_STATE, DIR_ANS), (DIR_ANS, AS_STATE)])
def test_a_reread_with_the_other_sub_type_keeps_the_cover_paused(direct_vm, direct_deploy, profile, one, two):
    w = make(direct_vm, direct_deploy, profile=profile, days=20)      # past the 2021 reasonable time
    assert desk_read(w, html=DIR_PAGE, model=one)["decision"] == "RECORD"
    a = w.cover.assess()
    assert a["decision"] == "PAUSED"
    r2 = desk_read(w, html=DIR_PAGE, model=two, url=COPY_URL)       # validators agree on the other sub-type
    assert r2["decision"] == "RECORD"                                # not a duplicate: the verdict differs
    s = cal(w)
    assert s["status"] == SPLIT and s["attributed_state"] == "VAR" and s["split_dates"] == ["2026-11-12"] and s["contested_dates"] == []
    b = w.cover.assess()
    assert b["decision"] == "PAUSED" and b["reason"] == a["reason"] and b["attributed_state"] == "VAR"
    # the same reading again is a duplicate, whichever address
    r3 = desk_read(w, html=DIR_PAGE, model=two, url=SITE + "gov/calder/2026-11-12-lantern-copy.html")
    assert r3["code"] == "N_DUPLICATE"


P2 = page("<p>The Government of Calder assesses that Ember Fox, a group operating at the direction of the Varnian State Security "
          "Bureau, was almost certainly responsible for the power-grid outage of 3 November 2026.</p>",
          title="Update on the November power outage", issued="Published 13 November 2026")
A2 = ans(attribution="STATE_DIRECTED", statement_date="2026-11-13", date_quote="Published 13 November 2026", incident_match="DESCRIBED",
         incident_quote="the power-grid outage of 3 November 2026",
         attribution_quote="Ember Fox, a group operating at the direction of the Varnian State Security Bureau, was almost certainly "
                           "responsible for the power-grid outage of 3 November 2026")


def test_a_later_refinement_to_a_directed_group_keeps_the_incident_named(direct_vm, direct_deploy):
    w = make(direct_vm, direct_deploy, profile="LMA5567A_2023", described=False)
    desk_read(w)                                                       # 12 Nov: Varn, the Lantern Grid outage named
    assert w.cover.assess()["decision"] == "PAUSED"
    r = desk_read(w, html=P2, model=A2, url=SITE + "gov/calder/2026-11-13-update.html")
    assert r["decision"] == "RECORD", r
    s = cal(w)
    assert s["status"] == "ATTRIBUTED_TO_STATE_DIRECTED_GROUP" and s["match"] == "NAMED"
    assert w.cover.assess()["decision"] == "PAUSED"


def test_leader_fields_beside_the_reading_are_bounded(mod):
    """Independent check, 17 Dec 2026: what the desk keeps from the leader beside the agreed reading (its page hash,
    its "why", the detail) is checked for shape by every validator."""
    from .test_consensus import g
    assert mod.well_formed(g())
    assert mod.well_formed(g(answer={"why": "x" * 200}))
    for bad in (g(detail="x"), g(answer={"why": "x" * 201}), g(answer={"why": 5}), g(page_sha256=""), g(page_sha256="AB" * 32),
                g(page_sha256="ab" * 33), g(page_sha256="zz" * 32)):
        with pytest.raises(ValueError):
            mod.well_formed(bad)
