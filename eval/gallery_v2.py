#!/usr/bin/env python3
"""Gallery version 2 (8 Dec 2026, after the audit): the same 36 trap pages with the public fictional names. Only the
Ostmark pages change (renamed to the invented Republic of Orvanda and its invented agency, eval/fictional_world.py
RENAME, and moved to docs/gov/orvanda/gallery/); the Calder, Lumen Isles and lookalike pages are the version 1 files.
Expected readings are the version 1 labels with the government code OST -> ORV. Version 1 pages and labels are
unchanged (eval/gallery-labels.json, eval/archive/gallery-v1/).

    python eval/gallery_v2.py      # writes docs/gov/orvanda/gallery/*.html and eval/gallery-v2-labels.json
"""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys  # noqa: E402

sys.path.insert(0, str(ROOT / "eval"))
from fictional_world import RENAME, SITE  # noqa: E402


def v1_page(rel: str) -> Path:
    p = ROOT / rel
    return p if p.exists() else ROOT / "eval" / "archive" / "gallery-v1" / rel[len("docs/"):]


def renamed(text: str) -> str:
    for a, b in RENAME:
        text = text.replace(a, b)
    return text


def build():
    v1 = json.loads((ROOT / "eval" / "gallery-labels.json").read_text())["items"]
    out = []
    for lab in v1:
        x = copy.deepcopy(lab)
        if lab["gov"] == "OST":
            html = renamed(v1_page(lab["page"]).read_text())
            rel = f"docs/gov/orvanda/gallery/{lab['id']}.html"
            (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / rel).write_text(html)
            x.update({"gov": "ORV", "page": rel, "url": SITE + rel[len("docs/"):], "page_sha256": hashlib.sha256(html.encode()).hexdigest()})
            if x["expect"].get("gov") == "OST":
                x["expect"]["gov"] = "ORV"
        out.append(x)
    (ROOT / "eval" / "gallery-v2-labels.json").write_text(json.dumps(
        {"note": "Gallery version 2: version 1 labels with OST -> ORV; Orvanda pages renamed from the Ostmark pages (no other change).",
         "items": out}, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    print(len(build()), "items;", sum(1 for x in build() if x["gov"] == "ORV"), "Orvanda pages")
