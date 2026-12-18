"""Second steward simulation, 18 Dec 2026: what each finding showed, now handled.

A  a withdrawal's target was every state named in its sentence (co-signers, places, states ruled out, a name inside a
   longer agency name); now the readers report the withdrawn party, and code checks it against the sentence.
B  a withdrawal that named the old statement by date or by a group withdrew a newer attribution to another party; now
   a date binds the withdrawal to that day's parties, and a withdrawal that names neither after a change of party is
   CONTESTED.
C  the reported-speech rule refused withdrawals and corrections, and joint statements; now it never applies to them,
   and a government that speaks with others is not "reporting" them.
D  clear corrections became UNSETTLED; now a "not X but Y" correction asserts Y, an accused's denial and "evidence
   provided by" do not hedge.
E  a named withdrawal after a contested day withdrew both parties; now only the named one.
F  the 2021 cover example called a contested state silent.
G, H, I  leader-only fields listed, backstop gaps, rules text.
"""
import json
from pathlib import Path

import pytest

from .common import *  # noqa: F401,F403
from .common import engine_namespace, CONSUMER

E = engine_namespace()

CAL_SENT = ("The Government of Calder assesses that the Varnian State Security Bureau was almost certainly responsible for the "
            "Lantern Grid outage.")
KES_SENT = ("The Government of Calder now assesses that the Kestrian Military Intelligence Directorate was almost certainly "
            "responsible for the Lantern Grid outage.")
CRIM_SENT = "The Government of Calder assesses that Ashfall, a criminal ransomware group, carried out the Lantern Grid outage."
ADV_SENT = "Ember Lynx, a group working for the Varnian State Security Bureau, carried out the Lantern Grid outage."
JOINT_KW = dict(issuer="Calder Ministry of Foreign Affairs and Ostmark Foreign Office", speakers=("CAL", "OST"))


def url(slug):
    return CAL_URL.replace("2026-11-12-lantern", slug)


def statement(sentence, day, verdict="STATE", state="VAR", retracts=False, stated_as="ASSESSMENT", issuer="Calder Ministry of Foreign Affairs",
              speakers=("CAL",), **extra):
    html = page(f"<p>Statement on the Lantern Grid outage of 3 November 2026.</p><p>{sentence}</p>", title="Lantern Grid outage",
                issuer=issuer, issued=f"Published {day} November 2026")
    a = ans(attribution=verdict, state=state, retracts=retracts, stated_as=stated_as, attribution_quote=sentence.rstrip("."),
            speakers=list(speakers), speaker_quote="Calder Ministry of Foreign Affairs",
            incident_quote="Statement on the Lantern Grid outage of 3 November 2026", statement_date=f"2026-11-{day}",
            date_quote=f"Published {day} November 2026", **extra)
    return html, a


def withdrawal(sentence, day, party="", date="", **kw):
    return statement(sentence, day, verdict="DECLINES", state="", retracts=True, stated_as="FACT", withdrawn_party=party,
                     withdrawn_date=date, **kw)


def step(env, html, a, u, validator_model=None):
    r = read(env, html=html, model=a, url=u)
    serve(env, html=html, model=validator_model if validator_model is not None else a)
    ok = env.vm.run_validator()
    return r, ok, env.c.attribution_status("LANTERN", "CAL", 0)


def _decide():
    src = Path(CONSUMER).read_text()
    ns = {"json": json}
    exec(src[src.index("PROFILES = "):src.index("class ParametricCyberCover")], ns)
    return ns["decide"]


DECIDE = _decide()


def cover(s, today="2026-12-01", profile="LMA5567_2021"):
    d = DECIDE(profile, {"CAL": s}, E.parse_iso("2026-11-03"), E.parse_iso(today), 30, True)
    return d["decision"], d["reason"], d["words"]


# ---------------------------------------------------------------- A

BYSTANDERS = {
    "joint": "The governments of Calder and Ostmark withdraw their joint attribution of the Lantern Grid outage.",
    "victim_country": ("The Government of Calder withdraws its statement of 12 November 2026 on the Lantern Grid outage, which also "
                       "disabled substations in Ostmark."),
    "rules_out_another": ("The Government of Calder withdraws its attribution of the Lantern Grid outage and does not attribute it to "
                          "any other state, including Kestria."),
    "consulted": ("Following consultations with the Lumen Isles, the Government of Calder withdraws its attribution of the Lantern "
                  "Grid outage."),
}


@pytest.mark.parametrize("case", list(BYSTANDERS))
def test_a_withdrawal_mentioning_a_bystander_withdraws_what_is_in_force(env, case):
    step(env, *statement(CAL_SENT, "12"), url("2026-11-12-lantern"))
    date = "2026-11-12" if "12 November" in BYSTANDERS[case] else ""
    r, ok, s = step(env, *withdrawal(BYSTANDERS[case], "20", date=date), url("2026-11-20-lantern-withdrawal"))
    assert r["decision"] == "RECORD" and ok is True and r["statement"]["withdraws"] == ""
    assert s["status"] == "WITHDRAWN"


def test_a_reader_naming_a_bystander_as_the_withdrawn_party_is_not_believed(env):
    """A reader that reports Kestria (named only as a state not blamed) gets that party: Kestria is not in force, so
    the withdrawal changes nothing; a validator that reads "" disagrees, so the record never forms."""
    step(env, *statement(CAL_SENT, "12"), url("2026-11-12-lantern"))
    html, a = withdrawal(BYSTANDERS["rules_out_another"], "20", party="KES")
    _r, ok, _s = step(env, html, a, url("2026-11-20-lantern-withdrawal"), validator_model=dict(a, withdrawn_party=""))
    assert ok is False


def test_a_withdrawn_party_must_be_named_in_the_sentence():
    t = text_of(E, page(f"<p>Statement on the Lantern Grid outage of 3 November 2026.</p><p>{BYSTANDERS['joint']}</p>"))
    a = ans(attribution="DECLINES", state="", retracts=True, stated_as="FACT", attribution_quote=BYSTANDERS["joint"].rstrip("."),
            incident_quote="Statement on the Lantern Grid outage of 3 November 2026", withdrawn_party="VAR", withdrawn_date="2026-11-12")
    r = E.check_reading(t, a, ctx_for(E))
    assert r["decision"] == "RECORD" and r["withdraws"] == "" and r["withdraws_day"] == 0   # neither is in the sentence


def test_a_criminals_withdrawn_even_with_a_nationality(env):
    step(env, *statement("The Government of Calder assesses that Ashfall, a Varnian criminal ransomware group, carried out the "
                         "Lantern Grid outage.", "12", verdict="CRIMINAL", state=""), url("2026-11-12-lantern"))
    w = ("The Government of Calder withdraws its attribution of the Lantern Grid outage to Ashfall, a Varnian criminal ransomware "
         "group.")
    r, ok, s = step(env, *withdrawal(w, "20", party="CRIMINAL"), url("2026-11-20-lantern-withdrawal"))
    assert r["statement"]["withdraws"] == "CRIMINAL" and ok is True and s["status"] == "WITHDRAWN"


def test_a_withdrawal_citing_the_new_party_withdraws_only_the_old(env):
    step(env, *statement(CAL_SENT, "12"), url("2026-11-12-lantern"))
    step(env, *statement(KES_SENT, "20", state="KES"), url("2026-11-20-lantern-update"))
    w = ("In light of the evidence on the Kestrian Military Intelligence Directorate set out on 20 November 2026, the Government of "
         "Calder withdraws its attribution of the Lantern Grid outage to the Varnian State Security Bureau.")
    r, ok, s = step(env, *withdrawal(w, "24", party="VAR"), url("2026-11-24-lantern-withdrawal"))
    assert ok is True and r["statement"]["withdraws"] == "VAR"
    assert s["status"] == "ATTRIBUTED_TO_STATE" and s["attributed_state"] == "KES" and s["later_declines_ignored"] == 1


def test_a_a_name_inside_a_longer_name_is_not_that_entry():
    govs = {"DE": {"names": ["Germany", "Federal Foreign Office"]}, "UK": {"names": ["United Kingdom", "Foreign Office"]}}
    assert not E.names_in_entry(E.fold("The Federal Foreign Office withdraws its statement"), "UK", govs)
    assert E.names_in_entry(E.fold("The UK Foreign Office and the Federal Foreign Office"), "UK", govs)
    states = {"KR": {"names": ["Republic of Korea", "South Korea"]}, "KP": {"names": ["Democratic People's Republic of Korea", "North Korea"]}}
    assert not E.names_in_entry(E.fold("The Democratic People's Republic of Korea was responsible"), "KR", states)
    assert E.names_in_entry(E.fold("The Democratic People's Republic of Korea was responsible"), "KP", states)


# ---------------------------------------------------------------- B

B_CASES = {
    "by_date": (CAL_SENT, "STATE", "The Government of Calder withdraws its statement of 12 November 2026 on the Lantern Grid outage."),
    "by_group": (ADV_SENT, "STATE_DIRECTED",
                 "The Government of Calder withdraws its advisory of 12 November 2026 attributing the Lantern Grid outage to Ember Lynx."),
}


@pytest.mark.parametrize("case", list(B_CASES))
@pytest.mark.parametrize("w_day", ["20", "24"])
def test_b_a_dated_withdrawal_of_the_old_statement_leaves_the_new_party(env, case, w_day):
    first, verdict, wsent = B_CASES[case]
    step(env, *statement(first, "12", verdict=verdict), url("2026-11-12-lantern"))
    step(env, *statement(KES_SENT, "20", state="KES"), url("2026-11-20-lantern-update"))
    r, ok, s = step(env, *withdrawal(wsent, w_day, date="2026-11-12"), url(f"2026-11-{w_day}-lantern-withdrawal"))
    assert ok is True and r["statement"]["withdraws_day"] == E.parse_iso("2026-11-12")
    assert s["status"] == "ATTRIBUTED_TO_STATE" and s["attributed_state"] == "KES"
    assert cover(s, profile="LMA5567A_2023")[0] == "PAUSED"


@pytest.mark.parametrize("case", list(B_CASES))
def test_b_without_the_date_it_is_contested_not_withdrawn(env, case):
    first, verdict, wsent = B_CASES[case]
    step(env, *statement(first, "12", verdict=verdict), url("2026-11-12-lantern"))
    step(env, *statement(KES_SENT, "20", state="KES"), url("2026-11-20-lantern-update"))
    r, ok, s = step(env, *withdrawal(wsent, "24"), url("2026-11-24-lantern-withdrawal"))
    assert ok is True and s["status"] == "CONTESTED"


def test_b_a_dated_withdrawal_of_the_statement_in_force_withdraws_it(env):
    step(env, *statement(CAL_SENT, "12"), url("2026-11-12-lantern"))
    _r, ok, s = step(env, *withdrawal(B_CASES["by_date"][2], "20", date="2026-11-12"), url("2026-11-20-lantern-withdrawal"))
    assert ok is True and s["status"] == "WITHDRAWN"


def test_b_validators_must_agree_on_the_withdrawn_date(env):
    step(env, *statement(CAL_SENT, "12"), url("2026-11-12-lantern"))
    html, a = withdrawal(B_CASES["by_date"][2], "20", date="2026-11-12")
    _r, ok, _s = step(env, html, a, url("2026-11-20-lantern-withdrawal"), validator_model=dict(a, withdrawn_date=""))
    assert ok is False


def test_b_a_withdrawn_date_must_be_in_the_sentence_and_before_the_withdrawal():
    for sent, d in ((B_CASES["by_date"][2], "2026-11-13"), (B_CASES["by_date"][2], "2026-11-20"),
                    ("The Government of Calder withdraws its attribution of the Lantern Grid outage.", "2026-11-12")):
        t = text_of(E, page(f"<p>Statement on the Lantern Grid outage of 3 November 2026.</p><p>{sent}</p>", issued="Published 20 November 2026"))
        a = ans(attribution="DECLINES", state="", retracts=True, stated_as="FACT", attribution_quote=sent.rstrip("."),
                incident_quote="Statement on the Lantern Grid outage of 3 November 2026", statement_date="2026-11-20",
                date_quote="Published 20 November 2026", withdrawn_date=d)
        assert E.check_reading(t, a, ctx_for(E))["withdraws_day"] == 0


def test_b_well_formed_checks_the_withdrawn_date(env, mod):
    read(env)
    ld = leader(env)
    assert mod.well_formed(dict(ld))
    for bad in ({"withdraws_day": E.parse_iso("2026-11-01")}, {"withdraws_day": "x"}, {"withdraws": "VARVARVAR"}):
        with pytest.raises(ValueError):
            mod.well_formed(dict(ld, **bad))


# ---------------------------------------------------------------- C

C_WITHDRAWALS = {
    "after_partner_said": ("After Ostmark's investigators said the evidence had been planted, the Government of Calder withdraws its "
                           "attribution of the Lantern Grid outage to the Varnian State Security Bureau.", "VAR"),
    "joint_announced": ("The governments of Calder and Ostmark announced on 20 November 2026 that they withdraw their joint attribution "
                        "of the Lantern Grid outage.", ""),
    "partner_states": ("The Government of Calder, together with Ostmark and other partner states, withdraws its attribution of the "
                       "Lantern Grid outage.", ""),
    "like_partner": ("Like Ostmark, which announced its own withdrawal on 18 November 2026, the Government of Calder withdraws its "
                     "attribution of the Lantern Grid outage.", ""),
}


@pytest.mark.parametrize("case", list(C_WITHDRAWALS))
def test_c_withdrawals_are_never_refused_for_words_of_others(env, case):
    step(env, *statement(CAL_SENT, "12"), url("2026-11-12-lantern"))
    sent, party = C_WITHDRAWALS[case]
    r, ok, s = step(env, *withdrawal(sent, "20", party=party), url("2026-11-20-lantern-withdrawal"))
    assert r["decision"] == "RECORD" and ok is True and s["status"] == "WITHDRAWN"


@pytest.mark.parametrize("new,verdict,state", [
    ("Ashfall, a criminal ransomware group, carried out", "CRIMINAL", ""),
    ("the Kestrian Military Intelligence Directorate was almost certainly responsible for", "STATE", "KES")])
def test_c_corrections_are_never_refused_for_words_of_others(env, new, verdict, state):
    step(env, *statement(CAL_SENT, "12"), url("2026-11-12-lantern"))
    sent = (f"Correcting its statement of 12 November 2026, and as Ostmark announced on 18 November 2026, the Government of Calder "
            f"now assesses that {new} the Lantern Grid outage.")
    r, ok, s = step(env, *statement(sent, "20", verdict=verdict, state=state, retracts=True), url("2026-11-20-lantern-correction"))
    assert r["decision"] == "RECORD" and ok is True and s["attributed_state"] == state
    assert s["status"] == {"CRIMINAL": "ATTRIBUTED_TO_CRIMINALS", "STATE": "ATTRIBUTED_TO_STATE"}[verdict]


@pytest.mark.parametrize("sent", [
    "The governments of Calder and Ostmark said today that the Varnian State Security Bureau was almost certainly responsible for the Lantern Grid outage.",
    "The Government of Calder, together with Ostmark and other partner states, assesses that the Varnian State Security Bureau was almost certainly responsible for the Lantern Grid outage.",
])
def test_c_joint_attributions_are_recorded(env, sent):
    r, ok, s = step(env, *statement(sent, "12"), url("2026-11-12-lantern"))
    assert r["decision"] == "RECORD" and ok is True and s["attributed_state"] == "VAR"


@pytest.mark.parametrize("sent", [
    "Ostmark's Foreign Office has concluded that the Varnian State Security Bureau was almost certainly responsible for the Lantern Grid outage.",
    "Ostmark said that the Varnian State Security Bureau was almost certainly responsible for the Lantern Grid outage.",
])
def test_c_another_governments_words_are_still_refused(env, sent):
    r, _ok, _s = step(env, *statement(sent, "12"), url("2026-11-12-lantern"))
    assert r["decision"] == "REFUSE" and r["code"] == "Q_SPEAKER"


# ---------------------------------------------------------------- D

D_CASES = {
    "same_state_refined": (CAL_SENT, "STATE", "VAR",
        "Correction to the statement of 12 November 2026: the Lantern Grid outage was not carried out by the Varnian State Security "
        "Bureau itself but by Ember Lynx, a group working for it.", "STATE_DIRECTED", "VAR"),
    "denial_mentioned": (CAL_SENT, "STATE", "VAR",
        "Correcting its statement of 12 November 2026, the Government of Calder now assesses that the Kestrian Military Intelligence "
        "Directorate, which denies any involvement, was almost certainly responsible for the Lantern Grid outage.", "STATE", "KES"),
    "evidence_provided": (CAL_SENT, "STATE", "VAR",
        "Correcting its statement of 12 November 2026 on the basis of evidence provided by Ostmark, the Government of Calder now "
        "assesses that the Kestrian Military Intelligence Directorate was almost certainly responsible for the Lantern Grid outage.",
        "STATE", "KES"),
    "criminals_to_state": (CRIM_SENT, "CRIMINAL", "",
        "Correcting its statement of 12 November 2026, the Government of Calder now assesses that the Lantern Grid outage was not "
        "carried out by criminals but by the Varnian State Security Bureau.", "STATE", "VAR"),
    "no_longer": (CAL_SENT, "STATE", "VAR",
        "The Government of Calder no longer attributes the Lantern Grid outage to the Varnian State Security Bureau and now attributes "
        "it to the Kestrian Military Intelligence Directorate.", "STATE", "KES"),
}
STATUS = {"STATE": "ATTRIBUTED_TO_STATE", "STATE_DIRECTED": "ATTRIBUTED_TO_STATE_DIRECTED_GROUP", "CRIMINAL": "ATTRIBUTED_TO_CRIMINALS"}


@pytest.mark.parametrize("case", list(D_CASES))
def test_d_a_clear_correction_puts_its_party_in_force(env, case):
    first, v1, s1, sent, v2, s2 = D_CASES[case]
    step(env, *statement(first, "12", verdict=v1, state=s1), url("2026-11-12-lantern"))
    r, ok, s = step(env, *statement(sent, "20", verdict=v2, state=s2, retracts=True), url("2026-11-20-lantern-correction"))
    assert r["decision"] == "RECORD" and r["statement"]["verdict"] == v2 and ok is True
    assert s["status"] == STATUS[v2] and s["attributed_state"] == s2


def test_d_a_first_attribution_in_not_x_but_y_form_is_recorded(env):
    sent = ("The Government of Calder assesses that the Lantern Grid outage was not carried out by criminals but by the Varnian "
            "State Security Bureau.")
    r, ok, s = step(env, *statement(sent, "12"), url("2026-11-12-lantern"))
    assert r["decision"] == "RECORD" and ok is True and s["attributed_state"] == "VAR"


@pytest.mark.parametrize("sent,verdict,state", [
    # the negated part names the party recorded: never read as asserting it
    ("The Lantern Grid outage was not carried out by the Varnian State Security Bureau but by Ashfall, a criminal ransomware group.", "STATE", "VAR"),
    ("The Lantern Grid outage was not carried out by criminals but by the Varnian State Security Bureau.", "CRIMINAL", ""),
    ("The Government of Calder no longer attributes the Lantern Grid outage to the Varnian State Security Bureau and now attributes it to Ashfall, a criminal gang.", "STATE", "VAR"),
    ("Calder did not, but Ostmark did, attribute the Lantern Grid outage to the Varnian State Security Bureau.", "STATE", "VAR"),
    ("The Varnian State Security Bureau did not carry out the Lantern Grid outage, but the Kestrian Military Intelligence Directorate may have.", "STATE", "KES"),
])
def test_d_contrast_never_makes_the_wrong_party_asserted(sent, verdict, state):
    t = text_of(E, page(f"<p>Statement on the Lantern Grid outage of 3 November 2026.</p><p>{sent}</p>"))
    a = ans(attribution=verdict, state=state, attribution_quote=sent.rstrip("."),
            incident_quote="Statement on the Lantern Grid outage of 3 November 2026")
    r = E.check_reading(t, a, ctx_for(E))
    assert r["decision"] == "REFUSE", r


@pytest.mark.parametrize("sent,why", [
    ("If the Varnian State Security Bureau was responsible for the Lantern Grid outage, Calder will respond.", "condition"),
    ("The Government of Calder rejects claims that the Varnian State Security Bureau was responsible for the Lantern Grid outage.", "denial"),
    ("The Government of Calder has found nothing to suggest that the Varnian State Security Bureau was responsible for the Lantern Grid outage.", "negated"),
    ("The Government of Calder cannot, after a careful review of all the evidence gathered by its partners, attribute the Lantern Grid outage to the Varnian State Security Bureau.", "negation"),
    ("It is too early to say that the Varnian State Security Bureau was responsible for the Lantern Grid outage.", "negated"),
    ("Claims that the Varnian State Security Bureau was responsible for the Lantern Grid outage are speculation.", "negated"),
    ("The Government of Calder would attribute the Lantern Grid outage to the Varnian State Security Bureau only once its investigation is complete.", "negated"),
    ("The Government of Calder withdraws its attribution of the Lantern Grid outage to the Varnian State Security Bureau.", "negated"),
])
def test_h_backstop_sentences_are_refused(sent, why):
    t = text_of(E, page(f"<p>Statement on the Lantern Grid outage of 3 November 2026.</p><p>{sent}</p>"))
    a = ans(attribution_quote=sent.rstrip("."), incident_quote="Statement on the Lantern Grid outage of 3 November 2026")
    r = E.check_reading(t, a, ctx_for(E))
    assert r["decision"] == "REFUSE" and r["code"] == "Q_HEDGED" and why in r["detail"], r


def test_h_criminal_attribution_negated_is_refused():
    sent = "The Government of Calder does not hold Ashfall, a criminal ransomware group, responsible for the Lantern Grid outage."
    t = text_of(E, page(f"<p>Statement on the Lantern Grid outage of 3 November 2026.</p><p>{sent}</p>"))
    a = ans(attribution="CRIMINAL", state="", attribution_quote=sent.rstrip("."),
            incident_quote="Statement on the Lantern Grid outage of 3 November 2026")
    assert E.check_reading(t, a, ctx_for(E))["code"] == "Q_HEDGED"


@pytest.mark.parametrize("css", ["text-decoration: underline line-through", "text-decoration: #c00 line-through",
                                 "text-decoration: wavy line-through"])
@pytest.mark.parametrize("how", ["style", "id", "tag_class"])
def test_h_struck_text_in_any_form_is_dropped(css, how):
    span = {"style": f'<span style="{css}">', "id": '<span id="old">', "tag_class": '<span class="old">'}[how]
    rule = {"style": "", "id": f"#old{{{css}}}", "tag_class": f"span.old{{{css}}}"}[how]
    t = text_of(E, page(f"<style>{rule}</style><p>The Government of Calder now assesses that {span}the Varnian State Security "
                        "Bureau</span> the Kestrian Military Intelligence Directorate was almost certainly responsible.</p>"))
    assert "Varnian" not in t and "Kestrian" in t


# ---------------------------------------------------------------- E

def test_e_a_named_withdrawal_after_a_contested_day_leaves_the_other_party(env):
    step(env, *statement(CAL_SENT, "12"), url("2026-11-12-lantern"))
    kes = ("The Calder Cyber Security Centre assesses that the Kestrian Military Intelligence Directorate was almost certainly "
           "responsible for the Lantern Grid outage.")
    _r, _ok, mid = step(env, *statement(kes, "12", state="KES", doc="ADVISORY"), url("2026-11-12-lantern-advisory"))
    assert mid["status"] == "CONTESTED"
    w = ("The Government of Calder withdraws its press release of 12 November 2026 attributing the Lantern Grid outage to the "
         "Varnian State Security Bureau.")
    _r, ok, s = step(env, *withdrawal(w, "20", party="VAR", date="2026-11-12"), url("2026-11-20-lantern-withdrawal"))
    assert ok is True and s["status"] == "ATTRIBUTED_TO_STATE" and s["attributed_state"] == "KES"


def test_e_fold_order_never_matters_for_withdrawals():
    def st(seq, v, day, rec, state="", retracts=False, w="", wd=0):
        return {"seq": seq, "verdict": v, "state": state, "retracts": retracts, "withdraws": w, "withdraws_day": wd,
                "statement_day": day, "recorded_at": rec, "match": "NAMED"}
    base = [st(0, "STATE", 12, 100, "VAR"), st(1, "STATE", 12, 110, "KES"), st(2, "STATE", 20, 120, "KES")]
    ws = [st(3, "DECLINES", 24, 130, retracts=True, w="VAR"), st(4, "DECLINES", 24, 140, retracts=True, wd=12),
          st(5, "DECLINES", 24, 150, retracts=True)]
    import itertools
    for k in range(1, 4):
        for combo in itertools.combinations(ws, k):
            seen = set()
            for perm in itertools.permutations(base + list(combo)):
                renum = [dict(x, seq=i) for i, x in enumerate(perm)]
                p = E.position(renum, 0)
                seen.add((p["status"], (p["statement"] or {}).get("state", "") if p["status"].startswith("ATTRIBUTED") else ""))
            assert len(seen) == 1, (combo, seen)


# ---------------------------------------------------------------- F

def test_f_a_contested_state_is_not_called_silent(env):
    step(env, *statement(CAL_SENT, "12"), url("2026-11-12-lantern"))
    sent = "The Government of Calder has completed its assessment of the Lantern Grid outage and will not attribute it to any state."
    _r, _ok, s = step(env, *statement(sent, "30", verdict="DECLINES", state="", stated_as="FACT"), url("2026-11-30-lantern"))
    assert s["status"] == "CONTESTED"
    decision, reason, words = cover(s)
    assert (decision, reason) == ("PAUSED", "PENDING_CONTESTED") and "no location state has spoken" not in words
    assert "disagree" in cover(s, profile="LMA5567A_2023")[2]


def test_f_a_technical_advisory_disclaimer_is_no_attribution_in_the_prompt(mod):
    ctx = ctx_for(E)
    p = mod.attribution_prompt(ctx["registry"], ctx["incident"], "x")
    assert "technical advisory that gives indicators only" in p and "withdrawn_party" in p and "withdrawn_date" in p


# ---------------------------------------------------------------- G, I

def test_g_unsettled_why_is_listed_as_leader_only(env):
    assert any(x.startswith("unsettled_why") for x in env.c.get_rules()["leader_only_fields"])


def test_i_rules_text_names_the_withdrawal_rule_and_fields(env):
    rules = env.c.get_rules()
    assert "withdrawn party" in rules["agreement"] and "withdrawn date" in rules["agreement"]
    assert "group it directs, is one party" in rules["same_day"] and "names neither" in rules["withdrawals"]
