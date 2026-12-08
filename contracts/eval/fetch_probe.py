# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
"""Attribution Desk fetch probe: can Studio's validators read an official statement page, and what text do they get?

A measurement tool, not part of the primitive. probe(url, mode) asks the leader to fetch the page (mode "get" =
gl.nondet.web.get through the same HTML-to-text cleaner the contract uses, "render" = gl.nondet.web.render as
text) and returns the status, the length, a SHA-256 and the cleaned text (cut at 60,000 characters). Validators
accept any well-formed result: this contract decides nothing and holds nothing. Test GEN only.
"""
from genlayer import *

import hashlib
import json
import unicodedata
from html.parser import HTMLParser

PAGE_CHARS = 60000
ZERO_WIDTH = ("​", "‌", "‍", "⁠", "⁡", "⁢", "⁣", "⁤", "﻿", "­", "᠎")
BIDI = ("‪", "‫", "‬", "‭", "‮", "⁦", "⁧", "⁨", "⁩", "‎", "‏", "؜")
def strip_controls(s: str) -> str:
    for c in ZERO_WIDTH + BIDI:
        s = s.replace(c, "")
    return s


class _Text(HTMLParser):
    """HTML to text, one line per block. Dropped: script, style and similar; elements a reader cannot see
    (hidden, aria-hidden, display:none, visibility:hidden); struck-through text (del, s, strike)."""
    SKIP = ("script", "style", "noscript", "template", "svg", "head", "del", "s", "strike", "iframe", "object")
    VOID = ("br", "hr", "img", "input", "meta", "link", "area", "base", "col", "embed", "source", "track", "wbr")
    BLOCK = ("p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "table", "section", "article",
             "header", "footer", "ul", "ol", "dt", "dd", "blockquote", "pre", "hr", "title", "main", "aside", "nav")

    HIDDEN_CLASSES = ("hidden", "hide", "d-none", "sr-only", "visually-hidden", "visuallyhidden", "invisible", "screen-reader-text")
    HIDING = ("display:none", "visibility:hidden", "font-size:0", "opacity:0;", "opacity:0}", "text-indent:-9999", "left:-9999",
              "clip:rect(0,0,0,0)", "height:0;overflow:hidden", "max-height:0")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip_tag, self.depth, self.css, self.in_style, self.hidden_classes = [], "", 0, [], 0, set(self.HIDDEN_CLASSES)

    def _hides(self, style: str) -> bool:
        st = style.lower().replace(" ", "") + ";"
        return any(h in st for h in self.HIDING) or st.startswith("opacity:0;") or ";opacity:0;" in st

    def _hidden(self, attrs) -> bool:
        for k, v in attrs:
            k = (k or "").lower()
            v = v or ""
            if k == "hidden" or (k == "aria-hidden" and v.lower().strip() == "true"):
                return True
            if k == "style" and self._hides(v):
                return True
            if k == "class" and any(c in self.hidden_classes for c in v.lower().split()):
                return True
        return False

    def _read_css(self, css: str) -> None:
        """Class selectors whose rule hides the element (".note{display:none}") join the hidden classes."""
        for rule in css.split("}"):
            sel, _b, body = rule.partition("{")
            if body and self._hides(body):
                for one in sel.split(","):
                    one = one.strip().lower()
                    if one.startswith(".") and all(ch.isalnum() or ch in "-_" for ch in one[1:]) and len(one) > 1:
                        self.hidden_classes.add(one[1:])

    def handle_starttag(self, tag, attrs):
        if tag == "style":
            self.in_style += 1
        if self.depth:
            if tag == self.skip_tag:
                self.depth += 1
            return
        if tag not in self.VOID and (tag in self.SKIP or self._hidden(attrs)):
            self.skip_tag, self.depth = tag, 1
            return
        if tag in self.BLOCK:
            self.out.append("\n")
        elif tag in ("td", "th"):
            self.out.append(" | ")

    def handle_startendtag(self, tag, attrs):
        if not self.depth and tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag == "style" and self.in_style:
            self.in_style -= 1
            self._read_css("".join(self.css))
            self.css = []
        if self.depth:
            if tag == self.skip_tag:
                self.depth -= 1
            return
        if tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if self.in_style:
            self.css.append(data)
        elif not self.depth:
            self.out.append(data)


def html_to_text(html) -> str:
    if isinstance(html, (bytes, bytearray)):
        html = bytes(html).decode("utf-8", "replace")
    p = _Text()
    try:
        p.feed(str(html))
        p.close()
    except Exception:
        return ""
    return "".join(p.out)


def clean_text(text) -> tuple:
    """(clean text, too_long): NFKC, controls stripped, spaces collapsed per line, blank lines dropped.
    Never cut: a page over PAGE_CHARS is refused whole (a correction at the bottom must not be lost)."""
    t = strip_controls(unicodedata.normalize("NFKC", str(text)))
    lines = []
    for raw in t.replace("\r", "\n").split("\n"):
        line = " ".join(raw.split())
        if line and line != "|":
            lines.append(line)
    out = "\n".join(lines)
    return (out, len(out) > PAGE_CHARS)




def _read(url: str, mode: str) -> dict:
    try:
        if mode == "render":
            text = str(gl.nondet.web.render(url, mode="text", wait_after_loaded="2000ms") or "")
            status = 200
        else:
            resp = gl.nondet.web.get(url)
            status = int(resp.status)
            text = html_to_text(resp.body or b"")
    except Exception as e:
        return {"ok": False, "status": 0, "error": str(e)[:300], "length": 0, "sha256": "", "text": ""}
    t, _long = clean_text(text)
    return {"ok": status == 200 and len(t) > 0, "status": status, "error": "", "length": len(t),
            "sha256": hashlib.sha256(t.encode("utf-8")).hexdigest(), "text": t[:PAGE_CHARS]}


class FetchProbe(gl.Contract):
    log: DynArray[str]

    def __init__(self):
        pass

    @gl.public.write
    def probe(self, url: str, mode: str) -> dict:
        def leader_fn() -> dict:
            return _read(url, mode)

        def validator_fn(res) -> bool:
            return isinstance(res, gl.vm.Return) and isinstance(res.calldata, dict)

        r = gl.vm.run_nondet_unsafe(leader_fn, validator_fn)
        self.log.append(json.dumps({"url": url, "mode": mode, "ok": r["ok"], "status": r["status"], "length": r["length"]}))
        return r

    @gl.public.view
    def count(self) -> int:
        return len(self.log)
