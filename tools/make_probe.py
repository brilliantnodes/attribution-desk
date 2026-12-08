#!/usr/bin/env python3
"""Build contracts/eval/reading_probe.py from contracts/attribution_desk.py: the same engine, prompt, reading, code
checks and consensus (exact agreement, refusals agree), but the page text arrives in the transaction instead of
being fetched, and nothing is stored. Used for the Day-1 agreement test and the trap-gallery and real-statement
readings on Studio before the pages are hosted. Run again after any change to the contract (a test checks they match).

    python tools/make_probe.py
"""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "contracts" / "attribution_desk.py"
OUT = ROOT / "contracts" / "eval" / "reading_probe.py"
CUT = "class AttributionDesk(gl.Contract):"

PROBE = '''class ReadingProbe(gl.Contract):
    """probe(key, page_text, gov, registry_json, incident_json, today): one consensus reading of a given page text,
    exactly as read_statement reads a fetched page (same prompt, same code checks, same agreement rule). Returns the
    leader's reading. Stores only a count. A measurement tool: decides nothing, holds nothing. Test GEN only."""
    count: u256

    def __init__(self):
        self.count = u256(0)

    @gl.public.write
    def probe(self, key: str, page_text: str, gov: str, registry_json: str, incident_json: str, today: str) -> dict:
        reg, p = registry_problem(registry_json)
        if p:
            raise gl.vm.UserError(p)
        d = parse_iso(today)
        inc, p = incident_problem(incident_json, reg, d)
        if p:
            raise gl.vm.UserError(p)
        if gov not in reg["governments"]:
            raise gl.vm.UserError("unknown gov")
        ctx = {"gov": gov, "registry": reg, "incident": inc, "today": d}
        text, too_long = clean_text(page_text)
        fetched = ("", "F_TOO_LONG") if too_long else ((text, "") if text else ("", "F_EMPTY"))

        def leader_fn() -> dict:
            return reading(reg, inc, ctx, fetched)

        def validator_fn(leader_result) -> bool:
            if not isinstance(leader_result, gl.vm.Return):
                return False
            try:
                leader = well_formed(leader_result.calldata)
            except Exception:
                return False
            if not leader_holds(fetched[0], fetched[1], ctx, leader):
                return False
            try:
                mine = reading(reg, inc, ctx, fetched)
            except Exception:
                return False
            return agree(mine, leader)

        r = well_formed(gl.vm.run_nondet_unsafe(leader_fn, validator_fn))
        self.count = u256(int(self.count) + 1)
        r["key"] = key
        return r
'''


def main():
    src = SRC.read_text()
    head = src[:src.index(CUT)]
    h = hashlib.sha256(SRC.read_bytes()).hexdigest()
    head = head.replace('"""Attribution Desk:', f'"""READING PROBE built by tools/make_probe.py from contracts/attribution_desk.py (sha256 {h}).\\n\\nAttribution Desk:', 1)
    OUT.write_text(head + PROBE)
    print("written", OUT, "from", h)


if __name__ == "__main__":
    main()
