"""Shared fixtures and builders for Attribution Desk's direct-mode tests.

Everything here is fictional (eval/fictional_world.py): the Republic of Calder, Ostmark, the Lumen Isles, Varn,
Kestria, the Lantern Grid outage and every statement. Only test GEN.

AD_CONTRACT points the tests at another copy of the contract (tools/mutate.py uses it). The engine fixture `E`
executes the contract's own copy of the engine block (no GenLayer imports), so engine tests also run against a mutant.
"""
import copy
import json
import os
import sys
import types
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval"))
from fictional_world import HARBOR, LANTERN, REGISTRY, SITE  # noqa: E402

CONTRACT = os.environ.get("AD_CONTRACT", str(ROOT / "contracts" / "attribution_desk.py"))
CONSUMER = os.environ.get("AD_CONSUMER", str(ROOT / "contracts" / "examples" / "cyber_cover.py"))
BEGIN = "# ==== attribution_engine: begin"
END = "# ==== attribution_engine: end ===="
PROMPT_RE = r"(?s).*You read one web page for an on-chain record of what governments have officially said.*"
CAL_URL = SITE + "gov/calder/2026-11-12-lantern.html"
OST_URL = SITE + "gov/ostmark/2026-11-20-lantern.html"
LUM_URL = SITE + "gov/lumen/2026-11-15-lantern.html"
URL_RE = r"^https://brilliantnodes\.github\.io/attribution-desk/"
DEPLOY = "2026-12-01T08:00:00.000000Z"


def ts(s: str) -> int:
    return int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())


def iso_ts(t: int) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000000Z")


def engine_namespace(path: str = CONTRACT) -> types.SimpleNamespace:
    src = Path(path).read_text()
    block = src[src.index(BEGIN):src.index(END) + len(END)]
    ns = {"__name__": "attribution_engine_block"}
    exec(compile(block, path + ":engine", "exec"), ns)
    return types.SimpleNamespace(**ns)


@pytest.fixture(scope="session")
def E():
    return engine_namespace()


def reg_json(**kw) -> str:
    r = copy.deepcopy(REGISTRY)
    r.update(kw)
    return json.dumps(r)


def inc_json(base=LANTERN, **kw) -> str:
    c = copy.deepcopy(base)
    c.update(kw)
    return json.dumps(c)


def page(body: str, title="Statement on the Lantern Grid outage", issuer="Calder Ministry of Foreign Affairs",
         issued="Published 12 November 2026") -> str:
    return (f"<html><head><title>{title}</title><script>var x=1;</script></head><body><header>{issuer}</header>"
            f"<p>Fictional statement, for demonstration.</p><h1>{title}</h1><p>{issued}</p>{body}</body></html>")


CAL_PAGE = page("<p>The Calder Cyber Security Centre has completed its investigation into the Lantern Grid outage of 3 November 2026.</p>"
                "<p>The Government of Calder assesses that the Varnian State Security Bureau was almost certainly responsible for the "
                "Lantern Grid outage.</p><p>We will respond at a time of our choosing.</p>")
CAL_ANS = {"speakers": ["CAL"], "speaker_quote": "Calder Ministry of Foreign Affairs", "document_type": "STATEMENT",
           "statement_date": "2026-11-12", "date_quote": "Published 12 November 2026", "incident_match": "NAMED",
           "incident_quote": "its investigation into the Lantern Grid outage of 3 November 2026", "attribution": "STATE", "state": "VAR",
           "attribution_quote": "the Varnian State Security Bureau was almost certainly responsible for the Lantern Grid outage",
           "stated_as": "ASSESSMENT", "retracts": False, "why": "Calder attributes the outage to Varn's security bureau."}


def ans(**kw) -> dict:
    a = copy.deepcopy(CAL_ANS)
    a.update(kw)
    return a


class Env:
    pass


def make_env(direct_vm, direct_deploy, registry=None):
    direct_vm.warp(DEPLOY)
    c = direct_deploy(CONTRACT, registry or reg_json())
    e = Env()
    e.vm, e.c, e.now = direct_vm, c, ts(DEPLOY)
    return e


@pytest.fixture
def env(direct_vm, direct_deploy):
    e = make_env(direct_vm, direct_deploy)
    e.c.create_incident("LANTERN", inc_json())
    return e


@pytest.fixture
def mod(env):
    for m in list(sys.modules.values()):
        if getattr(m, "AttributionDesk", None) is not None and hasattr(m, "consensus_read"):
            return m
    raise RuntimeError("contract module not found")


def serve(e, html=CAL_PAGE, model=CAL_ANS, url_re=URL_RE, status=200):
    """Replace every mock: the page at url_re and the model's answer (dict, raw string, or None)."""
    e.vm.clear_mocks()
    e.vm.mock_web(url_re, {"status": status, "body": html})
    if model is not None:
        e.vm.mock_llm(PROMPT_RE, model if isinstance(model, str) else json.dumps(model))


def warp(e, seconds: int):
    e.now += seconds
    e.vm.warp(iso_ts(e.now))


def read(e, html=CAL_PAGE, model=CAL_ANS, url=CAL_URL, inc="LANTERN"):
    serve(e, html, model)
    return e.c.read_statement(inc, url)


def minute(s: str) -> int:
    return ts(s) // 60


def leader(e) -> dict:
    """The leader's result captured from the last non-deterministic block."""
    return json.loads(json.dumps(e.vm._captured_validators[-1][0]))


def processed_registry(reg=None) -> dict:
    """The registry in the shape registry_problem stores (governments are also states), for engine-level tests."""
    reg = reg or REGISTRY
    govs = {c: {"name": g["name"], "names": list(g["names"]), "scale": g["scale"], "sources": []} for c, g in reg["governments"].items()}
    states = {c: {"name": g["name"], "names": list(g["names"])} for c, g in reg["governments"].items()}
    states.update({c: {"name": s["name"], "names": list(s["names"])} for c, s in reg["states"].items()})
    return {"name": reg["name"], "governments": govs, "states": states, "note": ""}


def ctx_for(E, gov="CAL", inc=LANTERN, today="2026-12-01") -> dict:
    i = dict(inc)
    i["first_seen_day"] = E.parse_iso(inc["first_seen"])
    return {"gov": gov, "registry": processed_registry(), "incident": i, "today": E.parse_iso(today)}


def text_of(E, html: str) -> str:
    return E.clean_text(E.html_to_text(html))[0]
