#!/usr/bin/env python3
"""Mutation check (adapted from Brilliant Nodes' Settlement Calendar tools/mutate.py): break
contracts/attribution_desk.py (and contracts/examples/cyber_cover.py) on purpose, one change at a time, and confirm the
direct tests catch every break.

    .venv/bin/python tools/mutate.py [numbers ...] [--jobs 6]

Each mutant is written to a temporary file and the tests are pointed at it with AD_CONTRACT / AD_CONSUMER (the engine
tests execute the mutant's own engine block); the contract itself is never modified. The result is written to
examples/mutation-result.txt with the SHA-256 of the files it was run on.
"""
import hashlib
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = "contracts/attribution_desk.py"
CONSUMER = "contracts/examples/cyber_cover.py"
TESTS = ["tests/direct/test_engine.py", "tests/direct/test_check.py", "tests/direct/test_consensus.py", "tests/direct/test_contract.py",
         "tests/direct/test_smoke.py", "tests/direct/test_gallery_labels.py", "tests/direct/test_consumer.py"]

MUTANTS = [
    # dates
    ("leap rule drops the 400-year exception", 'return 29 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 28', 'return 29 if (y % 4 == 0 and y % 100 != 0) else 28'),
    ("years outside 2000-2100 accepted", '    return 2000 <= y <= 2100 and 1 <= m <= 12', '    return 1900 <= y <= 2200 and 1 <= m <= 12'),
    ("year-first dates not read", '        if ch[:4].isdigit() and ch[4] in "-/." and ch[7] == ch[4]', '        if False and ch[:4].isdigit() and ch[4] in "-/." and ch[7] == ch[4]'),
    ("year-first dates inside longer numbers", '            if (i == 0 or not low[i - 1].isdigit()) and (i + 10 == n or not low[i + 10].isdigit()):\n                y, m, d = int(ch[:4])', '            if True:\n                y, m, d = int(ch[:4])'),
    ("day-first dotted dates not read", '        if ch[:2].isdigit() and ch[2] == "." and ch[3:5].isdigit() and ch[5] == "."', '        if False and ch[:2].isdigit() and ch[2] == "."'),
    ("month-first form not read", '        if k + 1 < len(toks) and 1 <= _num(toks[k + 1]) <= 31 and len(toks[k + 1]) <= 4:', '        if False:'),
    ("day-first form not read", '        if b >= 0 and 1 <= _num(toks[b]) <= 31 and len(toks[b]) <= 4:', '        if False:'),
    ("'19th of March' not read", '        if b >= 0 and toks[b] == "of":\n            b -= 1', '        if False:\n            b -= 1'),
    ("year-less dates count without a hint", '            yy = y if y > 0 else year_hint', '            yy = y if y > 0 else 2026'),
    ("German months unknown", 'ALL_MONTHS = dict(MONTHS, **GERMAN_MONTHS)', 'ALL_MONTHS = dict(MONTHS)'),
    ("umlauts not folded", '.lower().replace("ä", "a")', '.lower().replace("ä", "ä")'),
    ("ordinal suffix not stripped", 't2 = t[:-2] if len(t) > 2 and t[-2:] in ("st", "nd", "rd", "th") and t[:-2].isdigit() else t', 't2 = t'),
    ("'March of 2026' not read", '            if j < len(toks) and toks[j] == "of":\n                j += 1', '            if False:\n                j += 1'),
    ("incident time: window too early", '        if first_seen - 7 <= day <= first_seen + 60:', '        if first_seen - 8 <= day <= first_seen + 60:'),
    ("incident time: window too late", '        if first_seen - 7 <= day <= first_seen + 60:', '        if first_seen - 7 <= day <= first_seen + 61:'),
    ("incident time: next month not accepted", '    return bool(months_in(quote) & {(y, m), (ny, nm)})', '    return bool(months_in(quote) & {(y, m)})'),
    ("incident time: December does not roll the year", '    ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)', '    ny, nm = (y, m + 1)'),
    ("incident time: year-less dates ignored", '    for day in dates_in(quote, y):', '    for day in dates_in(quote):'),
    # likelihood and confidence
    ("ICD 203 likely band wrong", '"LIKELY": [55, 80],', '"LIKELY": [55, 75],'),
    ("PHIA highly likely band wrong", '"HIGHLY_LIKELY": [80, 90],', '"HIGHLY_LIKELY": [80, 95],'),
    ("PHIA almost certain band wrong", '"ALMOST_CERTAIN": [95, 100]}', '"ALMOST_CERTAIN": [95, 99]}'),
    ("highly likely read as very likely", '("highly likely", "HIGHLY_LIKELY")', '("highly likely", "VERY_LIKELY")'),
    ("realistic possibility unknown", '("realistic possibility", "REALISTIC_POSSIBILITY"), ', ''),
    ("probably not read", '("probably", "LIKELY"),', ''),
    ("substring matches allowed", '            if free and not (before.isalnum() and before.isascii()) and not (after.isalnum() and after.isascii()):', '            if free:'),
    ("overlapping matches allowed", '            free = not any(a < j and i < b for a, b in taken)', '            free = True'),
    ("negation ignored", '                if not (prev and prev[-1] in NEGATORS):', '                if True:'),
    ("hits in table order, not text order", '    return [t for _i, t in sorted(hits)]', '    return [t for _i, t in hits]'),
    ("mixed terms not flagged", '    if len(set(terms)) > 1:\n        return {"term": "MIXED"', '    if False:\n        return {"term": "MIXED"'),
    ("band from any scale", '    band = SCALES.get(scale, {}).get(terms[0], [])', '    band = SCALES.get(scale, {}).get(terms[0]) or SCALES["ICD203"].get(terms[0]) or SCALES["PHIA"].get(terms[0], [])'),
    ("confidence: moderate unknown", '("moderate confidence", "MODERATE"), ', ''),
    ("confidence mixed not flagged", '    return terms[0] if len(set(terms)) == 1 else "MIXED"', '    return terms[0]'),
    # page text, quotes, names
    ("scripts kept", '    SKIP = ("script", "style", "noscript", "template", "svg", "head", "del", "s", "strike", "iframe", "object")', '    SKIP = ("style", "noscript", "template", "svg", "head", "del", "s", "strike", "iframe", "object")'),
    ("hidden elements kept", '        if tag not in self.VOID and (tag in self.SKIP or self._hidden(attrs)):', '        if tag not in self.VOID and tag in self.SKIP:'),
    ("display:none kept", '    HIDING = ("display:none", "visibility:hidden",', '    HIDING = ("visibility:hidden",'),
    ("struck-through text kept", '    SKIP = ("script", "style", "noscript", "template", "svg", "head", "del", "s", "strike", "iframe", "object")', '    SKIP = ("script", "style", "noscript", "template", "svg", "head", "iframe", "object")'),
    ("stylesheet hidden classes ignored", '            if body and self._hides(body):', '            if False:'),
    ("long pages not refused", '    return (out, len(out) > PAGE_CHARS)', '    return (out, False)'),
    ("zero-width characters kept", '    for c in ZERO_WIDTH + BIDI:\n        s = s.replace(c, "")', '    for c in BIDI:\n        s = s.replace(c, "")'),
    ("quotes matched case-sensitively", '    t = "".join(QUOTE_FOLD.get(c, c) for c in t).casefold().replace("|", " ")', '    t = "".join(QUOTE_FOLD.get(c, c) for c in t).replace("|", " ")'),
    ("tiny quotes accepted", '    return MIN_QUOTE <= len(q) <= MAX_QUOTE and q in page_folded', '    return 1 <= len(q) <= MAX_QUOTE and q in page_folded'),
    ("quotes need not be on the page", '    return MIN_QUOTE <= len(q) <= MAX_QUOTE and q in page_folded', '    return MIN_QUOTE <= len(q) <= MAX_QUOTE'),
    ("over-long quotes accepted", '    return MIN_QUOTE <= len(q) <= MAX_QUOTE and q in page_folded', '    return MIN_QUOTE <= len(q) and q in page_folded'),
    ("names by substring", '            if not (before.isalnum() and before.isascii()) and not (after.isalnum() and after.isascii()):\n                return True\n            i = text_folded.find(nf, i + 1)', '            if True:\n                return True\n            i = text_folded.find(nf, i + 1)'),
    ("empty name matches anything", '        if not nf:\n            continue', '        if False:\n            continue'),
    ("sentence does not widen left", '        a = 0 if a < 0 else a + 1', '        a = i'),
    ("sentence does not widen right", '        b = min(ends) if ends else len(self.joined)', '        b = j'),
    ("sentence ignores line breaks", '        a = max(self.joined.rfind("\\n", 0, i), self.joined.rfind(". ", 0, i)', '        a = max(-1, self.joined.rfind(". ", 0, i)'),
    ("sentence ignores question marks", 'self.joined.find("! ", j), self.joined.find("? ", j)) if x >= 0]', 'self.joined.find("! ", j)) if x >= 0]'),
    ("injection tripwire off", '    if addresses_a_model(page_text):\n        return refusal("I_INJECTION", verdict)', '    if False:\n        return refusal("I_INJECTION", verdict)'),
    ("tripwire: phrases never match", '        if (" " in w or "." in w or ":" in w):\n            if w in f:\n                return True', '        if (" " in w or "." in w or ":" in w):\n            pass'),
    # check_reading
    ("bad match/attribution accepted", '    if not match or not verdict:\n        return refusal("S_SHAPE", verdict, "incident_match or attribution")', '    if False:\n        return refusal("S_SHAPE", verdict, "incident_match or attribution")'),
    ("campaign-level statements recorded", '    if match not in ("NAMED", "DESCRIBED"):', '    if match not in ("NAMED", "DESCRIBED", "CAMPAIGN"):'),
    ("no-attribution recorded", '    if verdict == "NO_ATTRIBUTION":\n        return refusal("M_NO_ATTRIBUTION", verdict)', '    if False:\n        return refusal("M_NO_ATTRIBUTION", verdict)'),
    ("unclear recorded", '    if verdict == "UNCLEAR":\n        return refusal("M_UNCLEAR", verdict)', '    if False:\n        return refusal("M_UNCLEAR", verdict)'),
    ("speakers shape unchecked", '    if not isinstance(speakers, list) or not all(isinstance(s_, str) for s_ in speakers) or len(speakers) > 12:', '    if not isinstance(speakers, list):'),
    ("URL government need not speak", '    if gov not in [s_.strip().upper() for s_ in speakers]:', '    if False:'),
    ("speaker quote not checked on page", '    if not page.has(sq):\n        return refusal("Q_NOT_ON_PAGE", verdict, "speaker quote")', '    if False:\n        return refusal("Q_NOT_ON_PAGE", verdict, "speaker quote")'),
    ("speaker quote need not name the government", '    if not names_in(fold(sq), govs[gov]["names"]):', '    if False:'),
    ("document type unchecked", '    if not doc:\n        return refusal("S_SHAPE", verdict, "document_type")', '    if False:\n        return refusal("S_SHAPE", verdict, "document_type")'),
    ("date need not be in its quote", '    if sday < 0 or not page.has(dq) or sday not in dates_in(dq):', '    if sday < 0 or not page.has(dq):'),
    ("date quote need not be on the page", '    if sday < 0 or not page.has(dq) or sday not in dates_in(dq):', '    if sday < 0 or sday not in dates_in(dq):'),
    ("statements before the incident accepted", '    if sday < inc["first_seen_day"]:', '    if sday < inc["first_seen_day"] - 1:'),
    ("future statements accepted", '    if sday > ctx["today"]:', '    if sday > ctx["today"] + 1:'),
    ("incident quote not checked on page", '    if not page.has(iq):\n        return refusal("Q_NOT_ON_PAGE", verdict, "incident quote")', '    if False:\n        return refusal("Q_NOT_ON_PAGE", verdict, "incident quote")'),
    ("named: incident name not required", '    if match == "NAMED" and not names_in(fold(iq), inc["names"]):', '    if False:'),
    ("described: incident time not required", '    if match == "DESCRIBED" and not names_incident_time(iq, inc["first_seen_day"]):', '    if False:'),
    ("attribution quote not checked on page", '    if not page.has(aq):\n        return refusal("Q_NOT_ON_PAGE", verdict, "attribution quote")', '    if False:\n        return refusal("Q_NOT_ON_PAGE", verdict, "attribution quote")'),
    ("unknown state accepted", '        if state not in states or state == gov:', '        if state == gov:'),
    ("a government may attribute to itself", '        if state not in states or state == gov:', '        if state not in states:'),
    ("state need not be named in the sentence", '        if not names_in(sentence, states[state]["names"]):', '        if False:'),
    ("state named only in the quote, not the sentence", '        if not names_in(sentence, states[state]["names"]):', '        if not names_in(fold(aq), states[state]["names"]):'),
    ("a state allowed with criminal or declines", '    elif state:\n        return refusal("S_STATE", verdict', '    elif False:\n        return refusal("S_STATE", verdict'),
    ("stated_as unchecked", '    if not stated:\n        return refusal("S_SHAPE", verdict, "stated_as")', '    if False:\n        return refusal("S_SHAPE", verdict, "stated_as")'),
    ("retracts unchecked", '    if not isinstance(retracts, bool):', '    if retracts is None:'),
    ("declines keeps likelihood words", '    if verdict == "DECLINES":\n        like, conf, stated', '    if False:\n        like, conf, stated'),
    ("likelihood scanned in the quote only", '        like, conf = likelihood_of(sentence, govs[gov]["scale"]), confidence_of(sentence)', '        like, conf = likelihood_of(fold(aq), govs[gov]["scale"]), confidence_of(fold(aq))'),
    ("hedge words do not force assessment", '        if like["term"] != "NONE" or conf != "NONE":\n            stated = "ASSESSMENT"', '        if False:\n            stated = "ASSESSMENT"'),
    ("scale of the wrong government", '        like, conf = likelihood_of(sentence, govs[gov]["scale"])', '        like, conf = likelihood_of(sentence, "PHIA")'),
    ("canonical ignores the state", ' r["gov"], VERDICT_CLASS[r["verdict"]], r["state"], r["match"],', ' r["gov"], VERDICT_CLASS[r["verdict"]], "", r["match"],'),
    ("canonical ignores the verdict class", ' r["gov"], VERDICT_CLASS[r["verdict"]], r["state"], r["match"],', ' r["gov"], "", r["state"], r["match"],'),
    ("canonical ignores the likelihood term", ' r["state"], r["match"], r["likelihood"]["term"], r["confidence"],', ' r["state"], r["match"], "", r["confidence"],'),
    ("canonical ignores the statement day", '            r["stated_as"], r["retracts"], r["statement_day"])', '            r["stated_as"], r["retracts"], 0)'),
    ("canonical ignores the match", ' VERDICT_CLASS[r["verdict"]], r["state"], r["match"], r["likelihood"]["term"]', ' VERDICT_CLASS[r["verdict"]], r["state"], "", r["likelihood"]["term"]'),
    ("criminal and declines in one class", '"CRIMINAL": "CRIMINAL", "DECLINES": "DECLINES"}', '"CRIMINAL": "OTHER", "DECLINES": "OTHER"}'),
    ("leader check ignores the sub-type and document type", 'AGREED_BY_CODE = ("gov", "verdict", "state", "match", "likelihood", "confidence", "stated_as", "retracts", "statement_day", "doc_type")',
     'AGREED_BY_CODE = ("gov", "state", "match", "likelihood", "confidence", "stated_as", "retracts", "statement_day")'),
    ("leader check accepts a refusing own answer", '    return mine["decision"] == "RECORD" and all(mine[k] == leader[k] for k in AGREED_BY_CODE)', '    return mine["decision"] != "RECORD" or all(mine[k] == leader[k] for k in AGREED_BY_CODE)'),
    # fold
    ("fold ignores as_of", '    known = [s_ for s_ in statements if not as_of or s_["recorded_at"] <= as_of]', '    known = list(statements)'),
    ("as_of strict", '    known = [s_ for s_ in statements if not as_of or s_["recorded_at"] <= as_of]', '    known = [s_ for s_ in statements if not as_of or s_["recorded_at"] < as_of]'),
    ("fold in recording order", '    known.sort(key=lambda s_: (s_["statement_day"], s_["seq"]))', '    known.sort(key=lambda s_: s_["seq"])'),
    ("later declines override an attribution", '            if cur is None or cur["verdict"] == "DECLINES":\n                cur, status = s_, "DECLINED"', '            if True:\n                cur, status = s_, "DECLINED"'),
    ("retraction ignored", '            elif s_["retracts"]:\n                cur, status, later = s_, "WITHDRAWN", 0', '            elif False:\n                cur, status, later = s_, "WITHDRAWN", 0'),
    ("criminal does not replace", '        if s_["verdict"] in ("STATE", "STATE_DIRECTED", "CRIMINAL"):', '        if s_["verdict"] in ("STATE", "STATE_DIRECTED"):'),
    # registry, incidents, URLs
    ("generic government names accepted", '        if fold(n) in generic or len(fold(n)) < 2:', '        if len(fold(n)) < 2:'),
    ("overlapping sources accepted", '                if o["host"] == src["host"] and (o["path"].startswith(src["path"]) or src["path"].startswith(o["path"])):', '                if False:'),
    ("overlap only one way", '                if o["host"] == src["host"] and (o["path"].startswith(src["path"]) or src["path"].startswith(o["path"])):', '                if o["host"] == src["host"] and o["path"].startswith(src["path"]):'),
    ("unknown scale accepted", '        if g.get("scale", "NONE") not in SCALE_NAMES:', '        if False:'),
    ("state code may repeat a government", '        if not _code_ok(code) or code in govs:', '        if not _code_ok(code):'),
    ("governments not states", '        states[code] = {"name": g["name"].strip(), "names": [n.strip() for n in g["names"]]}\n', ''),
    ("generic incident names accepted", '    p = _names_problem(names, 1, 8, GENERIC_INCIDENT_NAMES)', '    p = _names_problem(names, 1, 8, ())'),
    ("future incidents accepted", '    if fs < 0 or fs > today:', '    if fs < 0:'),
    ("location states need not be governments", ' isinstance(x, str) and x in reg["governments"] for x in locs):', ' isinstance(x, str) for x in locs):'),
    ("source host by suffix", '            if host == s_["host"] and path.startswith(s_["path"]):', '            if host.endswith(s_["host"]) and path.startswith(s_["path"]):'),
    ("source path not checked", '            if host == s_["host"] and path.startswith(s_["path"]):', '            if host == s_["host"]:'),
    ("source prefix need not end with /", '    if not path.endswith("/"):\n        return None, "a source prefix must end with /"', '    if False:\n        return None, "a source prefix must end with /"'),
    ("queries allowed", '    if "?" in url or "#" in url:', '    if "#" in url:'),
    ("dot segments allowed", '    if any(seg in (".", "..") for seg in segs):', '    if False:'),
    ("private hosts allowed", '    if _is_private_host(host):\n        return "", "", "the url must be on a public host name"', '    if False:\n        return "", "", "the url must be on a public host name"'),
    # fetch and consensus
    ("get mode ignores the status", '            if int(resp.status) != 200:\n                return "", "F_FETCH"', '            if False:\n                return "", "F_FETCH"'),
    ("too-long page truncated instead of refused", '    if too_long:\n        return "", "F_TOO_LONG"\n    if not out:', '    if False:\n        return "", "F_TOO_LONG"\n    if not out:'),
    ("validator trusts the leader's shape", '        try:\n            leader = well_formed(leader_result.calldata)\n        except Exception:\n            return False\n        fetched = fetch_page', '        leader = leader_result.calldata\n        fetched = fetch_page'),
    ("validator skips the quote check", '        if not leader_holds(text, why, ctx, leader):\n            return False', '        if False:\n            return False'),
    ("validator accepts on any RECORD", '    return canonical(mine) == canonical(leader)', '    return mine["decision"] == leader["decision"]'),
    ("well_formed: state/verdict pairing unchecked", '    if (r["verdict"] in ("STATE", "STATE_DIRECTED")) != bool(r["state"]):', '    if False:'),
    ("well_formed: band unchecked", '    if lk["band"] and (len(lk["band"]) != 2 or not all(_int_in(x, 0, 100) for x in lk["band"])):', '    if False:'),
    ("well_formed: refusal codes unchecked", '        if r["code"] not in CODES or r.get("layer") != LAYER[r["code"][0]]:', '        if False:'),
    ("well_formed: likelihood term unchecked", '    if not isinstance(lk, dict) or lk.get("term") not in TERMS', '    if not isinstance(lk, dict)'),
    ("JSON not cut out of surrounding text", '    if a >= 0 and b > a:\n        s = s[a:b]', '    if False:\n        s = s[a:b]'),
    # record and views
    ("duplicates stored", '                if s_["url"] == url and tuple(s_["canonical"]) == canonical(r)[1:]:', '                if False:'),
    ("duplicate across URLs", '                if s_["url"] == url and tuple(s_["canonical"]) == canonical(r)[1:]:', '                if tuple(s_["canonical"]) == canonical(r)[1:]:'),
    ("location_state flag wrong", '"location_state": r["gov"] in inc["location_states"], "recorded_at": now,', '"location_state": True, "recorded_at": now,'),
    ("index loses earlier statements", '            self.by_gov[k] = (idx + "," if idx else "") + str(seq)', '            self.by_gov[k] = str(seq)'),
    ("other governments not listed", '                self.inc_govs[incident_id] = (g + "," if g else "") + r["gov"]', '                self.inc_govs[incident_id] = g'),
    ("refusals always stored", '            if n_hour > MAX_REFUSALS_STORED_PER_HOUR:', '            if False:'),
    ("no URL cooldown", '        if uk in self.url_last and now - int(self.url_last[uk]) < URL_COOLDOWN_MIN:', '        if False:'),
    ("no statement cap", '        if self._count(self.recorded, incident_id) >= MAX_STATEMENTS_PER_INCIDENT:', '        if False:'),
    ("no creator cap", '        if self._count(self.creators, me) >= MAX_INCIDENTS_PER_CREATOR:', '        if False:'),
    ("clock may go backwards", '        now = max(int(self.clock), tx_minute(gl.message_raw["datetime"]))', '        now = tx_minute(gl.message_raw["datetime"])'),
    ("timeline in recording order", '        return sorted(out, key=lambda s_: (s_["statement_day"], s_["seq"]))', '        return sorted(out, key=lambda s_: s_["seq"])'),
    ("status ignores as_of", '        pos = position(self._gov_statements(incident_id, gov), as_of)', '        pos = position(self._gov_statements(incident_id, gov), 0)'),
    ("days after first seen wrong", '"days_after_first_seen": r["statement_day"] - inc["first_seen_day"],', '"days_after_first_seen": r["statement_day"] - inc["first_seen_day"] + 1,'),
    ("status for non-government state allowed", '        if not isinstance(state, str) or state not in self._reg()["governments"]:', '        if not isinstance(state, str) or state not in self._reg()["states"]:'),
]

CONSUMER_MUTANTS = [
    ("2023 profile pauses on criminals", 'STATE_LIKE = ("ATTRIBUTED_TO_STATE", "ATTRIBUTED_TO_STATE_DIRECTED_GROUP")', 'STATE_LIKE = ("ATTRIBUTED_TO_STATE", "ATTRIBUTED_TO_STATE_DIRECTED_GROUP", "ATTRIBUTED_TO_CRIMINALS")'),
    ("state-directed groups do not pause", 'STATE_LIKE = ("ATTRIBUTED_TO_STATE", "ATTRIBUTED_TO_STATE_DIRECTED_GROUP")', 'STATE_LIKE = ("ATTRIBUTED_TO_STATE",)'),
    ("described always accepted", '        if s["status"] in STATE_LIKE and (accept_described or s.get("match") == "NAMED"):', '        if s["status"] in STATE_LIKE:'),
    ("2023 profile gets a pending period", '    if profile == "LMA5567A_2023":\n        return {"decision": "PAYABLE"', '    if False:\n        return {"decision": "PAYABLE"'),
    ("2021 pending never ends", '    if silent and today - first_seen_day < reasonable_days:', '    if silent:'),
    ("2021 pending one day longer", '    if silent and today - first_seen_day < reasonable_days:', '    if silent and today - first_seen_day <= reasonable_days:'),
    ("2021 silent ignores declines", '    silent = all(s["status"] == "NO_STATEMENT" or s["status"] in STATE_LIKE for s in statuses.values())', '    silent = True'),
    ("pins not checked", '        inc = self._check_pins(d)', '        inc = d.get_incident(self.incident_id)'),
    ("registry pin not checked", '        if d.totals().get("registry_sha256") != pins["registry_sha256"]:', '        if False:'),
    ("cover locations not checked", '        if any(x not in inc["config"]["location_states"] for x in locs):', '        if False:'),
    ("preview ignores as_of", '        statuses = {st: d.attribution_status(self.incident_id, st, as_of)', '        statuses = {st: d.attribution_status(self.incident_id, st, 0)'),
    ("changes not logged", '        if prev.get("decision") != out["decision"] or prev.get("reason") != out["reason"]:', '        if False:'),
    ("profile unchecked", '        if profile not in PROFILES:', '        if False:'),
    ("first location in reverse order", '        st = sorted(counted)[0]', '        st = sorted(counted)[-1]'),
]


# Left out as equivalent (no test can tell them apart): "leader check passes when the validator cannot fetch" (a
# validator that cannot fetch also refuses in its own reading, so it rejects a RECORD either way).


def run(i, label, src, old, new, tmp, env, var="AD_CONTRACT", tests=None):
    path = tmp / f"mutant_{i:03d}.py"
    path.write_text(src.replace(old, new))
    r = subprocess.run([str(ROOT / ".venv" / "bin" / "python"), "-m", "pytest", *(tests or TESTS), "-q", "-x", "-p", "no:cacheprovider"],
                       cwd=ROOT, env={**env, var: str(path)}, capture_output=True, text=True)
    return i, label, r.returncode != 0


def main() -> int:
    args = sys.argv[1:]
    jobs = int(args[args.index("--jobs") + 1]) if "--jobs" in args else 4
    only = [a for a in args if a.isdigit() and (args.index(a) == 0 or args[args.index(a) - 1] != "--jobs")]
    src = (ROOT / SRC).read_text()
    csrc = (ROOT / CONSUMER).read_text()
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    tmp = Path(tempfile.mkdtemp(prefix="ad-mutants-"))
    todo, ctodo, bad = [], [], 0
    for i, (label, old, new) in enumerate(MUTANTS, 1):
        if only and str(i) not in only:
            continue
        if src.count(old) != 1:
            print(f"SETUP ERROR  {i} {label}: pattern found {src.count(old)} times")
            bad += 1
        todo.append((i, label, old, new))
    for k, (label, old, new) in enumerate(CONSUMER_MUTANTS, len(MUTANTS) + 1):
        if only and str(k) not in only:
            continue
        if csrc.count(old) != 1:
            print(f"SETUP ERROR  {k} {label}: pattern found {csrc.count(old)} times")
            bad += 1
        ctodo.append((k, label, old, new))
    if bad:
        return 2
    lines = []
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = [ex.submit(run, i, label, src, old, new, tmp, env) for i, label, old, new in todo]
        futs += [ex.submit(run, k, "ParametricCyberCover: " + label, csrc, o, n, tmp, env, "AD_CONSUMER", ["tests/direct/test_consumer.py"])
                 for k, label, o, n in ctodo]
        for f in futs:
            i, label, ok = f.result()
            line = f"{'caught ' if ok else 'MISSED '} {i:3d} {label}"
            print(line, flush=True)
            lines.append((ok, line))
    caught = sum(1 for ok, _l in lines if ok)
    missed = [l for ok, l in lines if not ok]
    summary = f"{caught} of {len(lines)} mutants caught" + (": missed " + "; ".join(m.split(None, 2)[2] for m in missed) if missed else "")
    print(summary)
    if not only:
        h = hashlib.sha256((ROOT / SRC).read_bytes()).hexdigest()
        hc = hashlib.sha256((ROOT / CONSUMER).read_bytes()).hexdigest()
        (ROOT / "examples" / "mutation-result.txt").write_text(
            f"Mutation run on {SRC} sha256 {h} and {CONSUMER} sha256 {hc}\n\n" + "\n".join(l for _o, l in lines) + "\n" + summary + "\n")
    return 0 if caught == len(lines) else 1


if __name__ == "__main__":
    sys.exit(main())
