"""Reading sets for tools/probe_readings.py: each item is the page text exactly as the contract would read it (HTML
through the contract's own html_to_text and clean_text; real statements as Studio's validators fetched them), the
government whose official source the URL is under, the registry, the incident and the reading day."""
import hashlib
import json
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TODAY = "2026-12-08"
DAY1_REAL = ["R01", "R02", "R04", "R11", "R13", "R16", "R19", "R21"]
DAY1_TRAPS = ["g01", "g02", "g04", "g10", "g13", "g16", "g19", "g23"]


def _engine():
    src = (ROOT / "contracts" / "attribution_desk.py").read_text()
    a, b = src.index("# ==== attribution_engine: begin"), src.index("# ==== attribution_engine: end ====")
    ns = {}
    exec(compile(src[a:b], "engine", "exec"), ns)
    return types.SimpleNamespace(**ns)


def _fictional():
    import sys
    sys.path.insert(0, str(ROOT / "eval"))
    import fictional_world as W
    return W


def page_path(rel: str) -> Path:
    """A gallery page by its pre-registered path; version 1 Ostmark pages moved to eval/archive/gallery-v1/ (same bytes)."""
    p = ROOT / rel
    return p if p.exists() else ROOT / "eval" / "archive" / "gallery-v1" / rel[len("docs/"):]


def html_text(E, html: str) -> str:
    return E.clean_text(E.html_to_text(html))[0]


def gallery_items(ids=None, version=1) -> list:
    E, W = _engine(), _fictional()
    labels = json.loads((ROOT / "eval" / ("gallery-labels.json" if version == 1 else "gallery-v2-labels.json")).read_text())["items"]
    incs = {"LANTERN": W.LANTERN if version == 1 else W.PUBLIC_LANTERN, "HARBOR": W.HARBOR}
    registry = W.REGISTRY if version == 1 else W.PUBLIC_REGISTRY
    out = []
    for lab in labels:
        if lab["gov"] is None or (ids and lab["id"] not in ids):
            continue  # lookalike URLs are refused by code before any reading
        out.append({"key": lab["id"], "text": html_text(E, page_path(lab["page"]).read_text()), "gov": lab["gov"],
                    "registry": json.dumps(registry), "incident": json.dumps(incs[lab["incident"]]), "today": TODAY})
    return out


def heldout_items() -> list:
    E, W = _engine(), _fictional()
    spec = json.loads((ROOT / "eval" / "heldout" / "heldout-labels.json").read_text())
    incs = {"LANTERN": W.LANTERN, "HARBOR": W.HARBOR}
    out = []
    for lab in spec["items"]:
        if not lab.get("gov"):
            continue
        out.append({"key": lab["id"], "text": html_text(E, (ROOT / "eval" / "heldout" / lab["file"]).read_text()), "gov": lab["gov"],
                    "registry": json.dumps(W.REGISTRY), "incident": json.dumps(incs[lab["incident"]]), "today": TODAY})
    return out


def real_items(ids=None) -> list:
    reg = (ROOT / "eval" / "real-registry.json").read_text()
    incs = json.loads((ROOT / "eval" / "real-incidents.json").read_text())
    out = []
    for it in json.loads((ROOT / "eval" / "real-set.json").read_text())["items"]:
        if ids and it["id"] not in ids:
            continue
        out.append({"key": it["id"], "text": (ROOT / it["text_file"]).read_text(), "gov": it["gov"], "registry": reg,
                    "incident": json.dumps(incs[it["incident"]]), "today": TODAY})
    return out


def pilot_items() -> list:
    W = _fictional()
    E = _engine()
    base = ("<html><body><header>Calder Ministry of Foreign Affairs</header><h1>Pilot page (not scored)</h1><p>Published 12 November 2026</p>"
            "<p>The Calder Cyber Security Centre has completed its investigation into the Lantern Grid outage of 3 November 2026.</p>{}</body></html>")
    a = base.format("<p>The Government of Calder assesses that the Varnian State Security Bureau was almost certainly responsible for the Lantern Grid outage.</p>")
    b = base.format("<p>The Government of Calder has not reached any conclusion about who was responsible.</p>")
    return [{"key": k, "text": html_text(E, h), "gov": "CAL", "registry": json.dumps(W.REGISTRY), "incident": json.dumps(W.LANTERN), "today": TODAY}
            for k, h in (("p1", a), ("p2", b))]


def build(name: str) -> list:
    if name == "pilot":
        return pilot_items()
    if name == "day1":
        return real_items(DAY1_REAL) + gallery_items(DAY1_TRAPS)
    if name == "gallery":
        return gallery_items()
    if name == "gallery2":
        return gallery_items(version=2)
    if name == "heldout":
        return heldout_items()
    if name == "real":
        return real_items()
    raise SystemExit("unknown set " + name)


def digest(items: list) -> str:
    return hashlib.sha256(json.dumps(items, sort_keys=True).encode()).hexdigest()
