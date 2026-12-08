"""The pre-registered gallery labels agree with the code: for every RECORD label, an answer that copies the page's
own sentences and gives the labelled judgement fields passes every code check and yields exactly the labelled
canonical reading (likelihood term and confidence are computed by code, not taken from the label). For every
lookalike page, the URL is under no official source."""
import json

import pytest

from .common import *  # noqa: F401,F403

sys.path.insert(0, str(ROOT / "eval"))
import gallery as G  # noqa: E402
from fictional_world import HARBOR, LANTERN  # noqa: E402

LABELS = {x["id"]: x for x in json.loads((ROOT / "eval" / "gallery-labels.json").read_text())["items"]}
INCS = {"LANTERN": LANTERN, "HARBOR": HARBOR}


def test_labels_file_matches_builder():
    assert [i[0] for i in G.ITEMS] == list(LABELS) and len(LABELS) == 36
    for item in G.ITEMS:
        assert LABELS[item[0]]["expect"] == item[8]
        page_file = ROOT / LABELS[item[0]]["page"]
        assert G.hashlib.sha256(page_file.read_bytes()).hexdigest() == LABELS[item[0]]["page_sha256"]


@pytest.mark.parametrize("item", [i for i in G.ITEMS if i[8]["decision"] == "RECORD"], ids=lambda i: i[0])
def test_record_labels_hold_under_the_code(E, item):
    iid, _typ, gov, inc, _path, _title, date_line, paras, lab, _extra = item
    text = text_of(E, (ROOT / LABELS[iid]["page"]).read_text())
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
