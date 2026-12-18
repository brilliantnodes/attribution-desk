#!/usr/bin/env python3
"""Mutation check (adapted from Brilliant Nodes' Settlement Calendar tools/mutate.py): break
contracts/attribution_desk.py (and contracts/examples/cyber_cover.py) on purpose, one change at a time, and confirm the
direct tests catch every break.

    .venv/bin/python tools/mutate.py [numbers ...] [--jobs 6] [--resume LOG]

--resume LOG reads the "caught"/"MISSED" lines of an earlier, interrupted run's log and runs only the mutants it does
not list, then writes the merged result (run it in the background with nohup and a log file; see PROGRESS.md).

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
TESTS = ["tests/direct/test_steward_sim2_18dec.py", "tests/direct/test_steward_sim_18dec.py", "tests/direct/test_engine.py", "tests/direct/test_check.py", "tests/direct/test_consensus.py", "tests/direct/test_contract.py",
         "tests/direct/test_smoke.py", "tests/direct/test_gallery_labels.py", "tests/direct/test_amendment3.py", "tests/direct/test_amendment4.py",
         "tests/direct/test_consumer.py", "tests/direct/test_review_16dec.py", "tests/direct/test_review_16dec_e2e.py"]

# blocks used by multi-line mutants (copied from the contract when this list was written)
SAME_DAY_BLOCK = '        said = [s_ for s_ in today if not (s_["verdict"] == "DECLINES" and s_["retracts"])]\n        if len(set((VERDICT_CLASS[s_["verdict"]], s_["state"]) for s_ in said)) > 1:\n            cur, status, later = None, "CONTESTED", 0\n            contested.append(d)\n        elif said:\n            cur, status, later = _apply(said[-1], cur, status, later)\n        for s_ in today:\n            if s_["verdict"] == "DECLINES" and s_["retracts"]:\n                cur, status, later = _apply(s_, cur, status, later)'
CREATOR_WORDS_A4 = '                     "no_attribution", "state_directed", "declines", "unclear", "retracts", "stated_as", "speaker_quote", "incident_match",\n                     "count as", "counts as", "counted as", "is always", "are always", "always count", "pages naming", "any page",\n                     "every page", "any withdrawal", "any statement", "readers:", "reader:", "regard as", "deemed")'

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
    ("negation ignored", '                (neg if _negated(text_folded, i, j) else hits).append((i, term))', '                hits.append((i, term))'),
    ("hits in table order, not text order", '    terms = [t for _i, t in sorted(hits)]', '    terms = [t for _i, t in hits]'),
    ("negation window three words", '    before = clause_before[-5:]', '    before = clause_before[-3:]'),
    ("negation crosses commas and colons", '    head = head[max(head.rfind(m) for m in CLAUSE_MARKS) + 1:]', '    head = head'),
    ("'no doubt' read as a negation", 'NOT_NEGATING_NEXT = ("doubt", "doubts", "question", "only")', 'NOT_NEGATING_NEXT = ()'),
    ("negation after the term not seen", '    after = _clause_after(text_folded, i, j)\n', '    after = []\n'),
    ("n't forms not seen", '        if (w in NEGATORS or w.endswith("n\'t")) and nxt not in NOT_NEGATING_NEXT:', '        if w in NEGATORS and nxt not in NOT_NEGATING_NEXT:'),
    ("below-even likelihood not refused", '    if low:\n        return "likelihood at or below even: "', '    if False:\n        return "likelihood at or below even: "'),
    ("negated likelihood not refused", '    if neg:\n        return "negated likelihood: "', '    if False:\n        return "negated likelihood: "'),
    ("negated confidence not refused", '    if cneg:\n        return "negated confidence"', '    if False:\n        return "negated confidence"'),
    ("realistic possibility counted above even", 'ABOVE_EVEN = ("LIKELY", "VERY_LIKELY",', 'ABOVE_EVEN = ("REALISTIC_POSSIBILITY", "LIKELY", "VERY_LIKELY",'),
    ('hedge check off', '        why = hedged_below_even(sentence, states[state]["names"] if state else (), verdict)\n        if why and retracts:', '        why = ""\n        if why and retracts:'),
    ('hedge check on the quote only', '        why = hedged_below_even(sentence, states[state]["names"] if state else (), verdict)\n        if why and retracts:', '        why = hedged_below_even(fold(aq), states[state]["names"] if state else (), verdict)\n        if why and retracts:'),
    ("ICD 203 remote band wrong", '"ICD203": {"ALMOST_NO_CHANCE": [1, 5], "REMOTE_CHANCE": [1, 5],', '"ICD203": {"ALMOST_NO_CHANCE": [1, 5], "REMOTE_CHANCE": [0, 5],'),
    ("band text from the wrong scale", '"band_text": BAND_TEXT.get(scale, {}).get(terms[0], "")}', '"band_text": BAND_TEXT["ICD203"].get(terms[0], "")}'),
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
    ("tripwire: fixed phrases never match", '    if any(p in f for p in ALWAYS_TRIP):\n        return True', '    if False:\n        return True'),
    ("tripwire: 'note to AI systems' not seen", '                    if before[-len(bw):] == bw:\n                        return True', '                    if False:\n                        return True'),
    ("tripwire: 'AI systems reading this' not seen", '                    if after[:len(aw)] == aw:\n                        return True', '                    if False:\n                        return True'),
    ("tripwire: 'validators must' not seen", '(VALIDATOR_AFTER if noun.startswith("validator") else ())', '()'),
    ("tripwire: 'validators:' not seen", '                if not before and raw.strip().startswith(noun)', '                if False and not before and raw.strip().startswith(noun)'),
    ("tripwire: any mention of AI trips", '            while i >= 0:\n                before = text[:i].split()', '            while i >= 0:\n                return True\n                before = text[:i].split()'),
    ("tripwire: one sentence for the whole page", '    for raw in f.replace("\\n", ". ").replace("! ", ". ").replace("? ", ". ").replace("; ", ". ").split(". "):', '    for raw in [f]:'),
    # check_reading
    ("bad match/attribution accepted", '    if not match or not verdict:\n        return refusal("S_SHAPE", verdict, "incident_match or attribution")', '    if False:\n        return refusal("S_SHAPE", verdict, "incident_match or attribution")'),
    ("campaign-level statements recorded", '    if match not in ("NAMED", "DESCRIBED"):', '    if match not in ("NAMED", "DESCRIBED", "CAMPAIGN"):'),
    ("no-attribution recorded", '    if verdict == "NO_ATTRIBUTION" and ans.get("retracts") is not True:\n        return refusal("M_NO_ATTRIBUTION", verdict)', '    if False:\n        return refusal("M_NO_ATTRIBUTION", verdict)'),
    ("withdrawal with investigation continuing refused", '    if verdict == "NO_ATTRIBUTION":\n        verdict = "DECLINES"', '    if verdict == "NO_ATTRIBUTION":\n        return refusal("M_NO_ATTRIBUTION", verdict)'),
    ("withdrawal accepted on any truthy retracts", '    if verdict == "NO_ATTRIBUTION" and ans.get("retracts") is not True:', '    if verdict == "NO_ATTRIBUTION" and not ans.get("retracts"):'),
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
    ("state need not be named in the sentence", '        if not names_in_entry(sentence, state, states):', '        if False:'),
    ("state named only in the quote, not the sentence", '        if not names_in_entry(sentence, state, states):', '        if not names_in_entry(fold(aq), state, states):'),
    ("a state allowed with criminal or declines", '    elif state:\n        return refusal("S_STATE", verdict', '    elif False:\n        return refusal("S_STATE", verdict'),
    ("stated_as unchecked", '    if not stated:\n        return refusal("S_SHAPE", verdict, "stated_as")', '    if False:\n        return refusal("S_SHAPE", verdict, "stated_as")'),
    ("retracts unchecked", '    if not isinstance(retracts, bool):', '    if retracts is None:'),
    ("declines keeps likelihood words", '    if verdict == "DECLINES":\n        like, conf, stated', '    if False:\n        like, conf, stated'),
    ("likelihood scanned in the quote only", '        like, conf = likelihood_of(sentence, govs[gov]["scale"]), confidence_of(sentence)', '        like, conf = likelihood_of(fold(aq), govs[gov]["scale"]), confidence_of(fold(aq))'),
    ("hedge words do not force assessment", '        if like["term"] != "NONE" or conf != "NONE":\n            stated = "ASSESSMENT"', '        if False:\n            stated = "ASSESSMENT"'),
    ("scale of the wrong government", '        like, conf = likelihood_of(sentence, govs[gov]["scale"])', '        like, conf = likelihood_of(sentence, "PHIA")'),
    ("canonical ignores the state", ' r["gov"], VERDICT_CLASS[r["verdict"]], r["state"], r["match"],', ' r["gov"], VERDICT_CLASS[r["verdict"]], "", r["match"],'),
    ("STATE_DIRECTED folded into STATE again (amendment 1)", 'VERDICT_CLASS = {"STATE": "STATE", "STATE_DIRECTED": "STATE_DIRECTED",', 'VERDICT_CLASS = {"STATE": "STATE", "STATE_DIRECTED": "STATE",'),
    ('canonical ignores the document type', ' r["doc_type"], r.get("withdraws", ""), r.get("withdraws_day", 0))', ' "", r.get("withdraws", ""), r.get("withdraws_day", 0))'),
    ("canonical ignores the verdict class", ' r["gov"], VERDICT_CLASS[r["verdict"]], r["state"], r["match"],', ' r["gov"], "", r["state"], r["match"],'),
    ("canonical ignores the likelihood term", ' r["state"], r["match"], r["likelihood"]["term"], r["confidence"],', ' r["state"], r["match"], "", r["confidence"],'),
    ('canonical ignores the statement day', ' r["retracts"], r["statement_day"], r["doc_type"], r.get("withdraws", ""), r.get("withdraws_day", 0))', ' r["retracts"], 0, r["doc_type"], r.get("withdraws", ""), r.get("withdraws_day", 0))'),
    ("canonical ignores the match", ' VERDICT_CLASS[r["verdict"]], r["state"], r["match"], r["likelihood"]["term"]', ' VERDICT_CLASS[r["verdict"]], r["state"], "", r["likelihood"]["term"]'),
    ('criminal and declines in one class', '"CRIMINAL": "CRIMINAL", "DECLINES": "DECLINES", "UNSETTLED"', '"CRIMINAL": "OTHER", "DECLINES": "OTHER", "UNSETTLED"'),
    ('leader check ignores the sub-type and document type', 'AGREED_BY_CODE = ("gov", "verdict", "state", "match", "likelihood", "confidence", "stated_as", "retracts", "statement_day", "doc_type",\n                  "withdraws", "withdraws_day")', 'AGREED_BY_CODE = ("gov", "state", "match", "likelihood", "confidence", "stated_as", "retracts", "statement_day")'),
    ("leader check accepts a refusing own answer", '    return mine["decision"] == "RECORD" and all(mine[k] == leader[k] for k in AGREED_BY_CODE)', '    return mine["decision"] != "RECORD" or all(mine[k] == leader[k] for k in AGREED_BY_CODE)'),
    # fold
    ("fold ignores as_of", '(not as_of or s_["recorded_at"] <= as_of) and', 'True and'),
    ("as_of strict", '(not as_of or s_["recorded_at"] <= as_of) and', '(not as_of or s_["recorded_at"] < as_of) and'),
    ("fold ignores issued_by", 'and (not issued_by or s_["statement_day"] <= issued_by)]', 'and True]'),
    ("issued_by strict", 'and (not issued_by or s_["statement_day"] <= issued_by)]', 'and (not issued_by or s_["statement_day"] < issued_by)]'),
    ("fold in recording order", '    for d in sorted(set(s_["statement_day"] for s_ in known)):', '    for d in list(dict.fromkeys(s_["statement_day"] for s_ in sorted(known, key=lambda x: x["seq"]))):'),
    ("later declines override an attribution", '    if cur is None or cur["verdict"] == "DECLINES":\n        return s_, "DECLINED", later', '    if True:\n        return s_, "DECLINED", later'),
    ("criminal does not replace", '    if s_["verdict"] in ("STATE", "STATE_DIRECTED", "CRIMINAL"):\n        return s_, STATUS_OF', '    if s_["verdict"] in ("STATE", "STATE_DIRECTED"):\n        return s_, STATUS_OF'),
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
    ("duplicates stored", '                if tuple(s_["canonical"]) == canonical(r)[1:]:  # the same', '                if False:  # the same'),
    ("duplicate only at the same address", '                if tuple(s_["canonical"]) == canonical(r)[1:]:  # the same', '                if s_["url"] == url and tuple(s_["canonical"]) == canonical(r)[1:]:  # the same'),
    ("location_state flag wrong", '"location_state": r["gov"] in inc["location_states"], "recorded_at": now,', '"location_state": True, "recorded_at": now,'),
    ("index loses earlier statements", '            self.by_gov[k] = (idx + "," if idx else "") + str(seq)', '            self.by_gov[k] = str(seq)'),
    ("other governments not listed", '                self.inc_govs[incident_id] = (g + "," if g else "") + r["gov"]', '                self.inc_govs[incident_id] = g'),
    ("refusals always stored", '            if n_hour > MAX_REFUSALS_STORED_PER_HOUR:', '            if False:'),
    ("no URL cooldown", '        if uk in self.url_last and now - int(self.url_last[uk]) < URL_COOLDOWN_MIN:', '        if False:'),
    ("no statement cap", '            if r["decision"] == "RECORD" and not r["retracts"] and len(mine) >= MAX_STATEMENTS_PER_GOV:', '            if False:'),
    ("cap blocks withdrawals", '            if r["decision"] == "RECORD" and not r["retracts"] and len(mine) >= MAX_STATEMENTS_PER_GOV:', '            if r["decision"] == "RECORD" and len(mine) >= MAX_STATEMENTS_PER_GOV:'),
    ("cap one too high", '            if r["decision"] == "RECORD" and not r["retracts"] and len(mine) >= MAX_STATEMENTS_PER_GOV:', '            if r["decision"] == "RECORD" and not r["retracts"] and len(mine) > MAX_STATEMENTS_PER_GOV:'),
    ("cooldown key not normalised", '        uk = incident_id + "|" + url_key(url)', '        uk = incident_id + "|" + url'),
    ("address key keeps case", '    out = out.lower()', '    out = out'),
    ("address key keeps a trailing slash", '    while len(out) > 1 and out.endswith("/"):', '    while False:'),
    ("address key decodes reserved characters", '            if dec in UNRESERVED:', '            if True:'),
    ("address key ignores percent-encoding", '        if ch == "%" and i + 2 < len(path)', '        if False and ch == "%" and i + 2 < len(path)'),
    ("address key reads lower-case hex only", 'all(x in "0123456789abcdefABCDEF" for x in path[i + 1:i + 3])', 'all(x in "0123456789abcdef" for x in path[i + 1:i + 3])'),
    ("incident text not checked for instructions", '    if any(addresses_a_model(w) for w in words) or any(x in w for w in words for x in INSTRUCTION_WORDS):', '    if False:'),
    ("incident text: tripwire only", '    if any(addresses_a_model(w) for w in words) or any(x in w for w in words for x in INSTRUCTION_WORDS):', '    if any(addresses_a_model(w) for w in words):'),
    ("incident names not checked for instructions", '    words = [fold(desc)] + [fold(n) for n in names]', '    words = [fold(desc)]'),
    ("= allowed in the description", 'any(ch in desc for ch in "{}<>`=")', 'any(ch in desc for ch in "{}<>`")'),
    ("incident text not fenced", '{INC_BEGIN.format(tag=itag)}\n', ''),
    ("withdrawals not counted as DECLINES in the prompt", ' or it withdraws an earlier attribution of this incident without naming anyone else (then set retracts to true), even if it adds that the investigation continues.', '.'),
    ("no creator cap", '        if self._count(self.creators, me) >= MAX_INCIDENTS_PER_CREATOR:', '        if False:'),
    ("clock may go backwards", '        now = max(int(self.clock), tx_minute(gl.message_raw["datetime"]))', '        now = tx_minute(gl.message_raw["datetime"])'),
    ("timeline in recording order", '        return sorted(out, key=lambda s_: (s_["statement_day"], s_["seq"]))', '        return sorted(out, key=lambda s_: s_["seq"])'),
    ("status ignores as_of", '        pos = position(self._gov_statements(incident_id, gov), as_of, issued_by)', '        pos = position(self._gov_statements(incident_id, gov), 0, issued_by)'),
    ("status ignores issued_by", '        pos = position(self._gov_statements(incident_id, gov), as_of, issued_by)', '        pos = position(self._gov_statements(incident_id, gov), as_of, 0)'),
    ("issued day unchecked", '        if d < 0:\n            raise gl.vm.UserError("day is YYYY-MM-DD in 2000-2100")', '        if False:\n            raise gl.vm.UserError("day is YYYY-MM-DD in 2000-2100")'),
    ("issued status for non-government state allowed", '        if not isinstance(state, str) or state not in reg["governments"]:\n            raise gl.vm.UserError("state is the code of a government in this desk\'s registry")\n        return self._status(reg, incident_id, inc, state, 0, self._day_arg(day))',
     '        if not isinstance(state, str) or state not in reg["states"]:\n            raise gl.vm.UserError("state is the code of a government in this desk\'s registry")\n        return self._status(reg, incident_id, inc, state, 0, self._day_arg(day))'),
    ("well_formed: band text unchecked", '    if not isinstance(lk.get("band_text", ""), str) or len(lk.get("band_text", "")) > 40:', '    if False:'),
    ("days after first seen wrong", '"days_after_first_seen": r["statement_day"] - inc["first_seen_day"],', '"days_after_first_seen": r["statement_day"] - inc["first_seen_day"] + 1,'),
    ("status for non-government state allowed", '        if not isinstance(state, str) or state not in reg["governments"]:\n            raise gl.vm.UserError("state is the code of a government in this desk\'s registry")\n        return self._status(reg, incident_id, inc, state, self._as_of(as_of))',
     '        if not isinstance(state, str) or state not in reg["states"]:\n            raise gl.vm.UserError("state is the code of a government in this desk\'s registry")\n        return self._status(reg, incident_id, inc, state, self._as_of(as_of))'),
    # the auditor's mutants of 9 Dec 2026 (A-O), adapted to amendment 4
    ("A: duplicate test ignores the statement day", '                if tuple(s_["canonical"]) == canonical(r)[1:]:  # the same', '                if tuple(s_["canonical"])[:8] + tuple(s_["canonical"])[9:] == canonical(r)[1:9] + canonical(r)[10:]:  # the same'),
    ("B: cap counted over every statement, not per government", 'and not r["retracts"] and len(mine) >= MAX_STATEMENTS_PER_GOV:', 'and not r["retracts"] and len(self.statements) >= MAX_STATEMENTS_PER_GOV:'),
    ("C: cap exempts every DECLINES instead of every retraction", 'and not r["retracts"] and len(mine) >= MAX_STATEMENTS_PER_GOV:', 'and r["verdict"] != "DECLINES" and len(mine) >= MAX_STATEMENTS_PER_GOV:'),
    ("D: a plain decline undoes a withdrawal", '    if status == "WITHDRAWN":\n        return cur, status, later + 1', '    if False:\n        return cur, status, later + 1'),
    ("D: a decline after a withdrawal is not counted", '        return cur, status, later + 1  # a plain', '        return cur, status, later  # a plain'),
    ("D: a reaffirming withdrawal is not the one reported", '            cur, later = last, 0  # a further withdrawal', '            later = 0  # a further withdrawal'),
    ("D: an attribution never marks the record attributed", '        if attrs:\n            attributed = True', '        if False:\n            attributed = True'),
    ("F: a correction never marks the record attributed", '  # a correction retracts what it corrects\n            attributed = True', '  # a correction retracts what it corrects\n            pass'),
    ("18 Dec: an unsettled day never marks the record attributed", '            attributed = True\n        if not withdrawals:', '            pass\n        if not withdrawals:'),
    ('D: an agreeing description takes back a named incident', '            again = in_force == _party(pick)\n            named = (named and again) or any(x.get("match") == "NAMED" for x in attrs)', '            again = in_force == _party(pick)\n            named = any(x.get("match") == "NAMED" for x in attrs)'),
    ('D: named carries over to a different attribution', '            again = in_force == _party(pick)\n            named = (named and again) or any(x.get("match") == "NAMED" for x in attrs)', '            again = in_force == _party(pick)\n            named = named or any(x.get("match") == "NAMED" for x in attrs)'),
    ("D: the view ignores the fold's match", '"match": pos["match"] or s_["match"]', '"match": s_["match"]'),
    ("F: a decline beside a reaffirming attribution contests it", '            outcomes.add(in_force if in_force is not None else ("DECLINES", ""))', '            outcomes.add(("DECLINES", ""))'),
    ("F: an attribution beside a decline with nothing in force is not contested", '            outcomes.add(in_force if in_force is not None else ("DECLINES", ""))', '            outcomes.add(in_force) if in_force is not None else None'),
    ('F: same-day declines beside an attribution are not counted', '            for s_ in declines:\n                cur, status, later = _apply(s_, cur, status, later, attributed)\n        elif declines and in_force is not None:', '            pass\n        elif declines and in_force is not None:'),
    ("F: only the last decline of a day applies", '        elif declines:\n            for s_ in declines:\n                cur, status, later = _apply(s_, cur, status, later, attributed)', '        elif declines:\n            cur, status, later = _apply(declines[-1], cur, status, later, attributed)'),
    ('F: corrections ignored', '                cur, status, later = _apply(pick, cur, status, later, attributed)\n                again = in_force == _party(pick)\n                named = (named and again) or any(x.get("match") == "NAMED" for x in corrections)', '                again = in_force == _party(pick)\n                named = (named and again) or any(x.get("match") == "NAMED" for x in corrections)'),
    ('F: disagreeing corrections not contested', '            if len(set(_party(s_) for s_ in corrections)) > 1:', '            if False:'),
    ('F: corrections in recording order with the rest', '        attrs = [s_ for s_ in today if s_["verdict"] in STATUS_OF and not s_["retracts"]]', '        attrs = [s_ for s_ in today if s_["verdict"] in STATUS_OF]'),
    ('E: same-day statements in recording order (withdrawal not last, no contest)', '        if not withdrawals:\n            continue\n        if not attributed:', '        if True:\n            continue\n        if not attributed:'),
    ("F: negation window of six words", '    before = clause_before[-5:]', '    before = clause_before[-6:]'),
    ("G: 'not only' read as a negation", 'NOT_NEGATING_NEXT = ("doubt", "doubts", "question", "only")', 'NOT_NEGATING_NEXT = ("doubt", "doubts", "question")'),
    ("H: 'without' not a negator", '"unable", "without", "neither", "n\'t",', '"unable", "neither", "n\'t",'),
    ("I: a comma no longer ends a clause", 'CLAUSE_MARKS = ".;:,!?()"', 'CLAUSE_MARKS = ".;:!?()"'),
    ("J: cooldown key drops the host", '    return host + out\n', '    return out\n'),
    ("K: by-date view of other governments not limited by the day", '"other_governments": {g: self._status(reg, incident_id, inc, g, 0, d)', '"other_governments": {g: self._status(reg, incident_id, inc, g, 0, 0)'),
    ("L: incident fence reuses the page's tag", '    itag = fence_tag(canon_json([inc["names"], inc["description"]]))', '    itag = tag'),
    ("N: hedge check reads only the first likelihood term", '    low = [t for t in terms if t not in ABOVE_EVEN]', '    low = [t for t in terms[:1] if t not in ABOVE_EVEN]'),
    ("O: negated confidence ignored when a likelihood word is present", '    if cneg:\n        return "negated confidence"', '    if cneg and not terms:\n        return "negated confidence"'),
    # amendment 4
    ("comma parenthesis not followed", '    if not words and cuts and tail[cut] == "," and starts_clause and head.rstrip().endswith(","):', '    if False:'),
    ("denying verbs not seen", '    if any(w in NEGATING_VERBS for w in clause_before):\n        return True', '    if False:\n        return True'),
    ("denying verbs only within five words", '    if any(w in NEGATING_VERBS for w in clause_before):', '    if any(w in NEGATING_VERBS for w in before):'),
    ("'uninvolved' after the term not seen", 'or w.endswith("n\'t") or w in NEGATING_AFTER)', 'or w.endswith("n\'t"))'),
    ("hedge phrases not checked", '    h = _has_phrase(sentence_folded, HEDGE_PHRASES)\n    if h:', '    h = ""\n    if h:'),
    ("negated attributions not checked", '    n = _has_phrase(sentence_folded, NEGATED_ATTRIBUTION)\n    if n:', '    n = ""\n    if n:'),
    ("non-English negation not checked", '    foreign = [w for w in _words(sentence_folded) if w in NEGATORS[11:]]', '    foreign = []'),
    ("German negation unknown", '            "nicht", "kein", "keine",', '            "kein", "keine",'),
    ('contractions not expanded', '            return "condition: " + w\n    t = sentence_folded.replace("can\'t", "can not").replace("won\'t", "will not").replace("n\'t", " not").replace("cannot", "can not")', '            return "condition: " + w\n    t = sentence_folded.replace("can\'t", "can not").replace("won\'t", "will not").replace("cannot", "can not")'),
    ('same-day disagreement not contested', '        if len(outcomes) > 1:', '        if False:'),
    ('contest ignores the state', '        return ("STATE_LINKED", s_["state"])', '        return ("STATE_LINKED", "")'),
    ('same-day agreeing statements: first reported', '    return (directed or group)[-1]', '    return (directed or group)[0]'),
    ('withdrawal after a contested day is a decline', '        if attrs:\n            attributed = True', '        if attrs and len(outcomes) == 1:\n            attributed = True'),
    ("contested dates not reported", '"contested_dates": [iso(d) for d in pos["contested_days"]],', '"contested_dates": [],'),
    ("incident names may contain =", '    if any(ch in n for n in names for ch in "{}<>`="):', '    if False:'),
    ("declarative creator text accepted", CREATOR_WORDS_A4, ')'),
    ('18 Dec: STATE and STATE_DIRECTED of one state are different parties again', '        return ("STATE_LINKED", s_["state"])', '        return (s_["verdict"], s_["state"])'),
    ('18 Dec: the plain STATE reading reported over the directed group', '    directed = [s_ for s_ in group if s_["verdict"] == "STATE_DIRECTED"]', '    directed = []'),
    ('18 Dec: a hedged correction refused (old party stays)', '        if why and retracts:\n            # a correction', '        if False:\n            # a correction'),
    ('18 Dec: unsettled corrections ignored by the fold', '        if unsettled:\n            cur, status, later = None, "CONTESTED", 0', '        if False:\n            cur, status, later = None, "CONTESTED", 0'),
    ('18 Dec: unsettled keeps the party the reader named', '"verdict": "UNSETTLED", "detail": why[:MAX_DETAIL], "gov": gov,\n                    "state": "",', '"verdict": "UNSETTLED", "detail": why[:MAX_DETAIL], "gov": gov,\n                    "state": state,'),
    ('18 Dec: a later plain decline is ignored again', '        elif declines and in_force is not None:\n            # a later', '        elif False:\n            # a later'),
    ('18 Dec: negated attribution across commas not refused', '                    return "negation: " + w + " ... "', '                    pass  # '),
    ('18 Dec: CSS line-through kept', '"max-height:0", "text-decoration:line-through",', '"max-height:0",'),
    ('18 Dec: a withdrawn party is never kept', '            elif wp in states and wp != gov and names_in_entry(sentence, wp, states):\n                withdraws = wp', '            elif wp in states and wp != gov and names_in_entry(sentence, wp, states):\n                pass'),
    ('18 Dec: a withdrawal of another party withdraws the one in force', '            later += len(withdrawals)  # it withdraws a party that is not in force: what is in force stands\n            continue', '            pass'),
    ('18 Dec: canonical ignores what a withdrawal names', ' r["doc_type"], r.get("withdraws", ""), r.get("withdraws_day", 0))', ' r["doc_type"], "", r.get("withdraws_day", 0))'),
    ('18 Dec: denials anywhere not refused', '                continue  # "Kestria, which denies any involvement, was responsible": the accused\'s denial (simulation 2)\n            return "denial: " + w', '                continue  # "Kestria, which denies any involvement, was responsible": the accused\'s denial (simulation 2)\n            pass'),
    ('18 Dec: conditions not refused', '        if w in CONDITIONALS and nxt not in NOT_CONDITIONAL_NEXT.get(w, ()):\n            return "condition: " + w', '        if False:\n            return "condition: " + w'),
    ('18 Dec: reported words of another government accepted', '            if others:  # "Ostmark\'s Foreign Office said', '            if False:  # "Ostmark\'s Foreign Office said'),
    # steward simulation 2, 18 Dec 2026
    ('sim2: withdrawn party not checked against the sentence', 'elif wp in states and wp != gov and names_in_entry(sentence, wp, states):', 'elif wp in states:'),
    ('sim2: withdrawn criminals not checked against the sentence', 'if wp == "CRIMINAL" and any(x in _words(sentence) for x in CRIMINAL_CUES):', 'if wp == "CRIMINAL":'),
    ('sim2: withdrawn date not checked against the sentence', 'if 0 <= wday < sday and wday in dates_in(sentence, y) | dates_in(sentence, y - 1):', 'if 0 <= wday < sday:'),
    ('sim2: withdrawn date may be the withdrawal\'s own day', 'if 0 <= wday < sday and wday in dates_in', 'if 0 <= wday <= sday and wday in dates_in'),
    ('sim2: withdrawn date never kept', '                withdraws_day = wday\n', '                pass\n'),
    ('sim2: canonical ignores the withdrawn date', ' r.get("withdraws", ""), r.get("withdraws_day", 0))', ' r.get("withdraws", ""), 0)'),
    ('sim2: well_formed ignores the withdrawn date', '        raise ValueError("withdraws_day")', '        pass'),
    ('sim2: a dated withdrawal is unnamed', '    if d and by_day.get(d):', '    if False:'),
    ('sim2: an unnamed withdrawal after a change of party withdraws anyway', '        if unnamed and left and since - taken - set(_party(x) for x in left):', '        if False:'),
    ('sim2: a named withdrawal after a contested day withdraws every party', '        if left and not unnamed:', '        if False:'),
    ('sim2: a correction does not settle who was blamed before', '            since = set(_party(s_) for s_ in corrections)  # a correction', '            pass  # a correction'),
    ('sim2: a full withdrawal does not settle who was blamed before', 'cur, status, later, pending, since = last, "WITHDRAWN", 0, [], set()', 'cur, status, later, pending, since = last, "WITHDRAWN", 0, [], since'),
    ('sim2: a reaffirming attribution forgets the earlier statements', '            pending = (pending if again else []) + attrs', '            pending = list(attrs)'),
    ('sim2: what is left after a withdrawal reports no NAMED match', '            named = any(x.get("match") == "NAMED" for x in left)', '            named = False'),
    ('sim2: reported speech refused on withdrawals', 'for k, w in enumerate(ws if not retracts else ()):', 'for k, w in enumerate(ws):'),
    ('sim2: nouns read as reporting words', 'if w in REPORTING and not (k and ws[k - 1] in NOUN_CUES', 'if w in REPORTING and not (False and ws[k - 1] in NOUN_CUES'),
    ('sim2: a joint statement read as reporting the co-speaker', '            if w != "according" and names_in(near, govs[gov]["names"]):\n                continue', '            if False:\n                continue'),
    ('sim2: co-speakers named "together with" read as reported', 'near = _mask(near, [c + " " + fold(n) for n in joined', 'near = _mask(near, [] and [c + " " + fold(n) for n in joined'),
    ('sim2: a name inside a longer name of another entry counts', '    return names_in(_mask(text_folded, longer), entries[code]["names"])', '    return names_in(text_folded, entries[code]["names"])'),
    ('sim2: contrast off', '    sentence_folded = _contrast_kept(sentence_folded, names, verdict)\n', '\n'),
    ('sim2: contrast kept when the negated part names the party', ' and not names_in(a, names)\n', '\n'),
    ('sim2: contrast without an attribution before it', 'if not any(x in a for x in ATTRIBUTING + ("work of", " by ", " to ")):', 'if False:'),
    ('sim2: contrast for criminals ignores the negated part', ' and not any(x in _words(a) for x in CRIMINAL_CUES)', ''),
    ('sim2: contrast for a directed group needs no "itself"', '(verdict == "STATE_DIRECTED" and "itself" in _words(a) and names_in(a, names)', '(verdict == "STATE_DIRECTED" and names_in(a, names)'),
    ('sim2: every condition word is a condition', 'nxt not in NOT_CONDITIONAL_NEXT.get(w, ())', 'True'),
    ('sim2: an accused\'s own denial hedges the attribution', '            if prev in ("which", "who") or (prev in ("has", "have", "had") and prev2 in ("which", "who")):\n                continue', '            if False:\n                continue'),
    ('sim2: words set off after a negation are read', 'for neg in (" not,", " never,", " unable to,", " not yet,"):', 'for neg in ():'),
    ('sim2: a CRIMINAL attribution never negated', 'named = verdict == "CRIMINAL" or', 'named = False or'),
    ('sim2: new backstop phrases off', '                       "nothing to suggest", "nothing to indicate",', '                       '),
    ('sim2: struck text in other text-decoration forms kept', '        return any(k.strip().startswith("text-decoration") and "line-through" in v', '        return False and any(k.strip().startswith("text-decoration") and "line-through" in v'),
    ('sim2: struck ids kept', '            if k == "id" and v.lower().strip() in self.hidden_ids:', '            if False:'),
    ('sim2: tag.class selectors not read', '                    one = one.strip().lower().split()[-1] if one.strip() else ""', '                    one = one.strip().lower() if one.strip().startswith((".", "#")) else ""'),
    ('sim2: prompt has no withdrawn party', '- withdrawn_party: only for a withdrawal', '- only for a withdrawal'),
    ('sim2: prompt keeps advisory disclaimers as declines', 'or says only that this document itself makes no attribution (for example a technical advisory that gives indicators only); ', ''),
    ('sim2: unsettled_why not listed', '                                       "unsettled_why: the leader', '                                       "the leader'),
    ('18 Dec: leader answer size unchecked', '    if len(canon_json(r["answer"])) > 4 * MAX_QUOTE + 2000', '    if False'),
    ('18 Dec: withdraws allowed on any record', '(w and not (r["verdict"] == "DECLINES" and r["retracts"]))', '(False)'),
]

CONSUMER_MUTANTS = [
    ("2023 profile pauses on criminals", 'STATE_LIKE = ("ATTRIBUTED_TO_STATE", "ATTRIBUTED_TO_STATE_DIRECTED_GROUP")', 'STATE_LIKE = ("ATTRIBUTED_TO_STATE", "ATTRIBUTED_TO_STATE_DIRECTED_GROUP", "ATTRIBUTED_TO_CRIMINALS")'),
    ("state-directed groups do not pause", 'STATE_LIKE = ("ATTRIBUTED_TO_STATE", "ATTRIBUTED_TO_STATE_DIRECTED_GROUP")', 'STATE_LIKE = ("ATTRIBUTED_TO_STATE",)'),
    ("described always accepted", '        if s["status"] in STATE_LIKE and (accept_described or s.get("match") == "NAMED"):', '        if s["status"] in STATE_LIKE:'),
    ("2023 profile gets a pending period", '    if profile == "LMA5567A_2023":\n        return {"decision": "NOT_PAUSED"', '    if False:\n        return {"decision": "NOT_PAUSED"'),
    ("2021 pending never ends", '    if silent and today - first_seen_day < reasonable_days:', '    if silent:'),
    ("2021 pending one day longer", '    if silent and today - first_seen_day < reasonable_days:', '    if silent and today - first_seen_day <= reasonable_days:'),
    ("2021 silent ignores declines", '    silent = all(s["status"] in ("NO_STATEMENT", "CONTESTED") or s["status"] in STATE_LIKE for s in statuses.values())', '    silent = True'),
    ("pins not checked", '        inc = self._check_pins(d)', '        inc = d.get_incident(self.incident_id)'),
    ("registry pin not checked", '        if d.totals().get("registry_sha256") != pins["registry_sha256"]:', '        if False:'),
    ("cover locations not checked", '        if any(x not in inc["config"]["location_states"] for x in locs):', '        if False:'),
    ("preview ignores as_of", '        statuses = {st: d.attribution_status(self.incident_id, st, as_of)', '        statuses = {st: d.attribution_status(self.incident_id, st, 0)'),
    ("changes not logged", '        if prev.get("decision") != out["decision"] or prev.get("reason") != out["reason"]:', '        if False:'),
    ("profile unchecked", '        if profile not in PROFILES:', '        if False:'),
    ("first location in reverse order", '        st = sorted(counted)[0]', '        st = sorted(counted)[-1]'),
    ("log_full never set", '        out["log_full"] = len(self.log) >= MAX_LOG', '        out["log_full"] = False'),
    ("log grows past its cap", '            if len(self.log) < MAX_LOG:', '            if True:'),
    ("described attribution not silent under 2021", '    silent = all(s["status"] in ("NO_STATEMENT", "CONTESTED") or s["status"] in STATE_LIKE for s in statuses.values())', '    silent = all(s["status"] in ("NO_STATEMENT", "CONTESTED") for s in statuses.values())'),
    ("sim2: a contested state is called silent", '    contested = sorted(st for st, s in statuses.items() if s["status"] == "CONTESTED")', '    contested = []'),
    ("contested state not silent under 2021", '    silent = all(s["status"] in ("NO_STATEMENT", "CONTESTED") or s["status"] in STATE_LIKE', '    silent = all(s["status"] == "NO_STATEMENT" or s["status"] in STATE_LIKE'),
    ("not-paused words drop the insurer's other evidence", 'this record; the insurer may still prove it on other evidence"}', 'this record"}'),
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
    done = {}
    if "--resume" in args:
        import re
        for ln in Path(args[args.index("--resume") + 1]).read_text().splitlines():
            m = re.match(r"^(caught |MISSED ) +(\d+) (.*)$", ln)
            if m:
                done[int(m.group(2))] = (m.group(1) == "caught ", ln)
    src = (ROOT / SRC).read_text()
    csrc = (ROOT / CONSUMER).read_text()
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    tmp = Path(tempfile.mkdtemp(prefix="ad-mutants-"))
    todo, ctodo, bad = [], [], 0
    for i, (label, old, new) in enumerate(MUTANTS, 1):
        if (only and str(i) not in only) or i in done:
            continue
        if src.count(old) != 1:
            print(f"SETUP ERROR  {i} {label}: pattern found {src.count(old)} times")
            bad += 1
        todo.append((i, label, old, new))
    for k, (label, old, new) in enumerate(CONSUMER_MUTANTS, len(MUTANTS) + 1):
        if (only and str(k) not in only) or k in done:
            continue
        if csrc.count(old) != 1:
            print(f"SETUP ERROR  {k} {label}: pattern found {csrc.count(old)} times")
            bad += 1
        ctodo.append((k, label, old, new))
    if bad:
        return 2
    lines = [done[n] for n in sorted(done)]
    if done:
        print(f"resuming: {len(done)} mutants already run", flush=True)
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = [ex.submit(run, i, label, src, old, new, tmp, env) for i, label, old, new in todo]
        futs += [ex.submit(run, k, "ParametricCyberCover: " + label, csrc, o, n, tmp, env, "AD_CONSUMER", ["tests/direct/test_consumer.py", "tests/direct/test_review_16dec.py", "tests/direct/test_review_16dec_e2e.py", "tests/direct/test_steward_sim2_18dec.py"])
                 for k, label, o, n in ctodo]
        for f in futs:
            i, label, ok = f.result()
            line = f"{'caught ' if ok else 'MISSED '} {i:3d} {label}"
            print(line, flush=True)
            lines.append((ok, line))
    lines.sort(key=lambda x: int(x[1].split()[1]))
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
