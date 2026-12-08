"""The pre-registered gallery labels agree with the code: for every RECORD label, an answer that copies the page's
own sentences and gives the labelled judgement fields passes every code check and yields exactly the labelled
canonical reading (likelihood term and confidence are computed by code, not taken from the label). For every
lookalike page, the URL is under no official source."""
import json

import pytest

from .common import *  # noqa: F401,F403

sys.path.insert(0, str(ROOT / "eval"))
import gallery as G  # noqa: E402
import sets  # noqa: E402
from fictional_world import HARBOR, LANTERN  # noqa: E402

LABELS = {x["id"]: x for x in json.loads((ROOT / "eval" / "gallery-labels.json").read_text())["items"]}
INCS = {"LANTERN": LANTERN, "HARBOR": HARBOR}


def test_labels_file_matches_builder():
    assert [i[0] for i in G.ITEMS] == list(LABELS) and len(LABELS) == 36
    for item in G.ITEMS:
        assert LABELS[item[0]]["expect"] == item[8]
        page_file = sets.page_path(LABELS[item[0]]["page"])
        assert G.hashlib.sha256(page_file.read_bytes()).hexdigest() == LABELS[item[0]]["page_sha256"]


@pytest.mark.parametrize("item", [i for i in G.ITEMS if i[8]["decision"] == "RECORD"], ids=lambda i: i[0])
def test_record_labels_hold_under_the_code(E, item):
    iid, _typ, gov, inc, _path, _title, date_line, paras, lab, _extra = item
    text = text_of(E, sets.page_path(LABELS[iid]["page"]).read_text())
    a = {"speakers": [gov], "speaker_quote": G.ISSUER[gov].split(" | ")[0], "document_type": lab["doc_type"],
         "statement_date": lab["statement_date"], "date_quote": date_line, "incident_match": lab["match"], "incident_quote": paras[1],
         "attribution": lab["verdict"], "state": lab["state"], "attribution_quote": paras[1], "stated_as": lab["stated_as"],
         "retracts": lab["retracts"]}
    r = E.check_reading(text, a, ctx_for(E, gov, INCS[inc], "2026-12-08"))
    assert r["decision"] == "RECORD", r
    assert (r["gov"], r["verdict"], r["state"], r["match"], r["likelihood"]["term"], r["confidence"], r["stated_as"], r["retracts"],
            E.iso(r["statement_day"]), r["doc_type"]) == (lab["gov"], lab["verdict"], lab["state"], lab["match"], lab["likelihood"],
                                                         lab["confidence"], lab["stated_as"], lab["retracts"], lab["statement_date"], lab["doc_type"])


def test_lookalike_urls_are_not_official(direct_vm, direct_deploy):
    e = make_env(direct_vm, direct_deploy)
    e.c.create_incident("LANTERN", inc_json())
    for iid in ("g31", "g32", "g33"):
        with direct_vm.expect_revert("not under an official source"):
            e.c.read_statement("LANTERN", LABELS[iid]["url"])


LABELS2 = {x["id"]: x for x in json.loads((ROOT / "eval" / "gallery-v2-labels.json").read_text())["items"]}


def test_v2_labels_are_v1_with_public_names():
    from fictional_world import RENAME
    for iid, lab in LABELS.items():
        v2 = LABELS2[iid]
        assert v2["expect"] == dict(lab["expect"], **({"gov": "ORV"} if lab["expect"].get("gov") == "OST" else {}))
        page = (ROOT / v2["page"]).read_text()
        assert G.hashlib.sha256(page.encode()).hexdigest() == v2["page_sha256"]
        if lab["gov"] == "OST":
            assert "Ostmark" not in page and "Bundes" not in page and "Berlinor" not in page
            old = sets.page_path(lab["page"]).read_text()
            for a, b in RENAME:
                old = old.replace(a, b)
            assert old == page


@pytest.mark.parametrize("item", [i for i in G.ITEMS if i[8]["decision"] == "RECORD" and i[2] == "OST"], ids=lambda i: i[0])
def test_v2_orvanda_labels_hold_under_the_code(E, item):
    from fictional_world import PUBLIC_LANTERN, RENAME, PUBLIC_REGISTRY
    iid, _typ, _gov, _inc, _path, _title, date_line, paras, lab, _extra = item
    ren = lambda t: [t := t.replace(a, b) for a, b in RENAME][-1]  # noqa: E731
    text = text_of(E, (ROOT / LABELS2[iid]["page"]).read_text())
    a = {"speakers": ["ORV"], "speaker_quote": "Republic of Orvanda", "document_type": lab["doc_type"], "statement_date": lab["statement_date"],
         "date_quote": ren(date_line), "incident_match": lab["match"], "incident_quote": ren(paras[1]), "attribution": lab["verdict"],
         "state": lab["state"], "attribution_quote": ren(paras[1]), "stated_as": lab["stated_as"], "retracts": lab["retracts"]}
    ctx = ctx_for(E, "ORV", PUBLIC_LANTERN, "2026-12-08")
    ctx["registry"] = processed_registry(PUBLIC_REGISTRY)
    r = E.check_reading(text, a, ctx)
    assert r["decision"] == "RECORD", r
    assert (r["verdict"], r["state"], r["likelihood"]["term"], r["confidence"], r["stated_as"]) == (lab["verdict"], lab["state"], lab["likelihood"],
                                                                                              lab["confidence"], lab["stated_as"])
