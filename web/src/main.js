import "./style.css";
import { createClient, createAccount, generatePrivateKey, abi } from "genlayer-js";
import { studionet } from "genlayer-js/chains";
// Studio refuses a write without a fee distribution: writes go through genlayer-js 2 with a fee estimate (as tools/studio.py does).
import { createClient as createWriter, createAccount as createAccountW } from "genlayer-js-studio";
import { studionet as studionetW } from "genlayer-js-studio/chains";
import { TRY_ADDRESS, EXPLORER, REPO, BASE } from "./config.js";

const params = new URLSearchParams(location.search);
const asked = params.get("contract");
const ADDRESS = asked && /^0x[0-9a-fA-F]{40}$/.test(asked) ? asked : TRY_ADDRESS;  // anything else is ignored
const OTHER = !!asked && ADDRESS.toLowerCase() !== TRY_ADDRESS.toLowerCase();
const $ = (id) => document.getElementById(id);
const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = String(text); return n; };
const link = (href, text) => { const a = el("a", null, text); a.href = href; a.target = "_blank"; a.rel = "noopener noreferrer"; return a; };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const short = (e) => String((e && (e.shortMessage || e.message)) || e).slice(0, 300);
const store = { get: (k) => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch {} } };
$("repo-link").href = REPO; $("repo-foot").href = REPO;

// ---------------------------------------------------------------- the invented story (the trap pages g07, g01 and g02)
const FIRST = Date.UTC(2026, 10, 3) / 86400000;          // 3 Nov 2026
const day = (d) => FIRST + d;
const nice = (dn) => new Date(dn * 86400000).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
const NAMES = { CAL: "Calder", ORV: "Orvanda", LUM: "the Lumen Isles", VAR: "Varn", KES: "Kestria" };
const words = (t) => t.toLowerCase().replaceAll("_", " ");
const cap = (x) => x[0].toUpperCase() + x.slice(1);
const poss = (g) => (g === "LUM" ? "The Lumen Isles'" : NAMES[g] + "'s");
// how each scale writes its bands (the UK yardstick writes "about" and "under"; ICD 203 gives plain ranges)
const BAND_TEXT = {
  PHIA: { REMOTE_CHANCE: "above 0% to about 5%", HIGHLY_UNLIKELY: "about 10% to 20%", UNLIKELY: "about 25% to 35%", REALISTIC_POSSIBILITY: "about 40% to under 50%",
    LIKELY: "about 55% to 75%", HIGHLY_LIKELY: "about 80% to 90%", ALMOST_CERTAIN: "about 95% to under 100%" },
  ICD203: { ALMOST_NO_CHANCE: "1% to 5%", REMOTE_CHANCE: "1% to 5%", VERY_UNLIKELY: "5% to 20%", UNLIKELY: "20% to 45%", IMPROBABLE: "20% to 45%", ROUGHLY_EVEN: "45% to 55%",
    LIKELY: "55% to 80%", VERY_LIKELY: "80% to 95%", ALMOST_CERTAIN: "95% to 99%", NEARLY_CERTAIN: "95% to 99%" },
};
const SCALE_NAME = { PHIA: "UK yardstick", ICD203: "US scale" };
const bandText = (scale, term) => (BAND_TEXT[scale] || {})[term] || "";
const STORY = [
  { d: 6, gov: "LUM", loc: false, state: "VAR", like: "NONE", conf: "NONE", stated: "ASSESSMENT", quote: "The Lumen Isles Cyber Directorate judges that the Republic of Varn was responsible for the Lantern Grid outage." },
  { d: 9, gov: "CAL", loc: true, state: "VAR", like: "ALMOST_CERTAIN", scale: "PHIA", conf: "NONE", stated: "ASSESSMENT", quote: "The Government of Calder assesses that the Varnian State Security Bureau was almost certainly responsible for the Lantern Grid outage." },
  { d: 17, gov: "ORV", loc: true, state: "KES", like: "VERY_LIKELY", scale: "ICD203", conf: "HIGH", stated: "ASSESSMENT", quote: "The Orvanda National Cyber Office assesses with high confidence that Kestrian military intelligence very likely carried out the Lantern Grid outage." },
];
function said(s) {
  const how = [s.like !== "NONE" ? `${words(s.like)}, ${bandText(s.scale, s.like)} on the ${SCALE_NAME[s.scale]}` : "", s.conf !== "NONE" ? `${words(s.conf)} confidence` : ""].filter(Boolean).join("; ");
  return `${poss(s.gov)} government says: ${NAMES[s.state]}${how ? " (" + how + ")" : " (stated as an " + words(s.stated) + ")"}`;
}
function drawStory() {
  const k = +$("asof").value; const asOf = day(k);
  $("asof-label").textContent = nice(asOf);
  const tl = $("timeline"); tl.replaceChildren();
  const axis = el("div", "axis"); tl.append(axis);
  const mark = (d, cls, label) => { const m = el("div", "mark " + cls); m.style.left = `${(d / 40) * 100}%`; m.append(el("span", null, label)); axis.append(m); };
  mark(0, "attack", "3 Nov: attack");
  STORY.forEach((s) => mark(s.d, s.loc ? "loc" : "third", `${nice(day(s.d)).slice(0, 6).trim()}: ${cap(NAMES[s.gov])}`));
  const now = el("div", "now"); now.style.left = `${(k / 40) * 100}%`; axis.append(now);
  const legend = el("ul", "legend"); legend.append(el("li", "attack", "3 Nov 2026: the attack"));
  STORY.forEach((s) => legend.append(el("li", s.loc ? "loc" : "third", `${nice(day(s.d))}: ${cap(NAMES[s.gov])} ${s.gov === "LUM" ? "speak (their computers were not hit)" : "speaks"}`)));
  tl.append(legend);
  const lamps = $("lamps"); lamps.replaceChildren();
  for (const gov of ["CAL", "ORV", "LUM"]) {
    const s = STORY.filter((x) => x.gov === gov && x.d <= k).pop();
    const c = el("div", "lamp " + (s ? "on" : "off"));
    c.append(el("div", "lamp-h", `${cap(NAMES[gov])} · ${gov === "LUM" ? "its computers were not hit" : "hit computers sit here"}`));
    c.append(el("div", "lamp-b", s ? said(s) : "No official statement yet."));
    if (s) c.append(el("q", "lamp-q", s.quote));
    lamps.append(c);
  }
  const anyLoc = STORY.some((x) => x.loc && x.d <= k);
  const p = $("profiles"); p.replaceChildren();
  const box = (title, paused, label, why) => { const b = el("div", "card prof " + (paused ? "paused" : "pay")); b.append(el("h3", null, title), el("div", "dec", label), el("p", "small", why)); p.append(b); };
  box("Example cover, 2023 wording (the LMA's 2023 model clause, LMA5567A)", anyLoc, anyLoc ? "Paused" : "Not paused",
    anyLoc ? "A government where the hit computers sit has blamed a state. The clause says the parties may consider that as evidence, so this example cover pauses for review." :
      "No government where the hit computers sit has blamed a state. The insurer may still try to prove the exclusion on other evidence. The Lumen Isles' view does not count here: their computers were not hit.");
  box("Example cover, 2021 wording (earlier clause, withdrawn in January 2023)", anyLoc || k < 30, anyLoc ? "Paused" : (k < 30 ? "Paused (waiting)" : "Not paused"),
    anyLoc ? "The government where the computers sit has blamed a state: under the 2021 wording that is the main factor." :
      (k < 30 ? `Waiting for that government: ${30 - k} days left of a 30-day "reasonable time" (our example's number; the clause says only "an unreasonable length of time").` :
        "The reasonable time has passed: the insurer must now prove who was behind it. That is not the same as the policy paying."));
  $("story-fine").textContent = "Fine print: the example cover never decides cover. Its 2023 pause is this example's design choice (the clause itself has no pause); some insurers' own 2023 clauses keep the 2021 wait-then-prove logic. The Orvanda sentence puts confidence and likelihood in one sentence, which ICD 203 asks analysts not to do; the record keeps them as separate fields. The live contract answers both ways: by the date on the statement, as the slider does (attribution_status_issued), and by when the statement was recorded on the desk (attribution_status with 'as of').";
}
$("asof").addEventListener("input", drawStory);

// ---------------------------------------------------------------- the two scales
const ICD = { ALMOST_NO_CHANCE: [1, 5], VERY_UNLIKELY: [5, 20], UNLIKELY: [20, 45], ROUGHLY_EVEN: [45, 55], LIKELY: [55, 80], VERY_LIKELY: [80, 95], ALMOST_CERTAIN: [95, 99] };
const PHIA = { REMOTE_CHANCE: [0, 5], HIGHLY_UNLIKELY: [10, 20], UNLIKELY: [25, 35], REALISTIC_POSSIBILITY: [40, 50], LIKELY: [55, 75], HIGHLY_LIKELY: [80, 90], ALMOST_CERTAIN: [95, 100] };
const ICD_ALIAS = { REMOTE_CHANCE: "ALMOST_NO_CHANCE" };   // ICD 203 lists "remote" with "almost no chance"
const PHRASES = [["almost certainly", "ALMOST_CERTAIN"], ["highly likely", "HIGHLY_LIKELY"], ["very likely", "VERY_LIKELY"], ["likely", "LIKELY"], ["probably", "LIKELY"],
  ["realistic possibility", "REALISTIC_POSSIBILITY"], ["roughly even chance", "ROUGHLY_EVEN"], ["unlikely", "UNLIKELY"], ["highly unlikely", "HIGHLY_UNLIKELY"],
  ["very unlikely", "VERY_UNLIKELY"], ["remote chance", "REMOTE_CHANCE"], ["almost no chance", "ALMOST_NO_CHANCE"], ["with high confidence", "CONF"]];
function drawYard() {
  const [phrase, term] = PHRASES[+$("phrase").value];
  const y = $("yard"); y.replaceChildren();
  for (const [name, scale, key] of [["US scale (ICD 203)", ICD, "ICD203"], ["UK yardstick", PHIA, "PHIA"]]) {
    const t = key === "ICD203" ? (ICD_ALIAS[term] || term) : term;
    const row = el("div", "yrow"); row.append(el("div", "ylab", name)); const bar = el("div", "ybar");
    for (const [x, [lo, hi]] of Object.entries(scale)) { const s = el("div", "yseg" + (x === t ? " hit" : "")); s.style.left = `${lo}%`; s.style.width = `${Math.max(hi - lo, 1.5)}%`; s.title = `${words(x)}: ${bandText(key, x)}`; bar.append(s); }
    row.append(bar);
    row.append(el("div", "yval", term === "CONF" ? "confidence: no percentage" : scale[t] ? `"${phrase}" → ${bandText(key, t)}` : `"${phrase}" → not on this scale: no percentage`));
    y.append(row);
  }
}
PHRASES.forEach(([p], i) => { const o = el("option", null, p); o.value = i; $("phrase").append(o); });
$("phrase").addEventListener("change", drawYard);

// ---------------------------------------------------------------- evidence (docs/results.json, built by tools/report.py)
async function evidence() {
  let R; try { R = await (await fetch("results.json")).json(); } catch { $("ev-intro").textContent = "Results file not found."; return; }
  $("ev-intro").textContent = R.intro;
  const tiles = $("tiles"); tiles.replaceChildren();
  for (const t of R.tiles) { const d = el("div", "tile"); d.append(el("div", "num", t.num), el("div", "lab", t.label)); tiles.append(d); }
  const tb = $("traps").querySelector("tbody"); tb.replaceChildren();
  for (const r of R.trap_types) { const tr = el("tr"); [r.type, r.n, r.expected, r.e1, r.e2].forEach((v) => tr.append(el("td", null, v))); tb.append(tr); }
  $("ev-note").textContent = R.note;
}

// ---------------------------------------------------------------- try it on Studio
const RPC = studionet.rpcUrls.default.http[0];
const reader = createClient({ chain: studionet });
let me = null;
function plain(v) {
  if (v instanceof Map) return Object.fromEntries([...v.entries()].map(([k, x]) => [k, plain(x)]));
  if (Array.isArray(v)) return v.map(plain);
  if (typeof v === "bigint") return Number(v);
  if (v && typeof v === "object") return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, plain(x)]));
  return v;
}
async function view(functionName, args) {
  for (let i = 0; ; i++) {
    try { return plain(await reader.readContract({ address: ADDRESS, functionName, args })); }
    catch (e) { if (i >= 4) throw e; await sleep(1500 * (i + 1)); }
  }
}
const err = (m) => { $("acct-error").textContent = m; $("acct-error").hidden = !m; };
const incId = () => (me ? "T" + me.address.slice(2, 12).toUpperCase() : "");
function account() {
  let key = store.get("attributiondesk.key");
  if (!key) { key = generatePrivateKey(); store.set("attributiondesk.key", key); }
  const a = createAccount(key);
  me = { client: createWriter({ chain: studionetW, account: createAccountW(key) }), address: a.address };
  $("acct").textContent = a.address.slice(0, 10) + "…"; $("incid").textContent = incId(); balance();
}
async function balance() { if (!me) return; try { const b = await reader.getBalance({ address: me.address }); $("bal").textContent = `${(Number(b) / 1e18).toFixed(2)} GEN`; } catch {} }
async function faucet() {
  const body = `{"jsonrpc":"2.0","id":1,"method":"sim_fundAccount","params":["${me.address}",20000000000000000000]}`;
  const j = await (await fetch(RPC, { method: "POST", headers: { "content-type": "application/json" }, body })).json();
  if (j.error) throw new Error(j.error.message || "faucet error");
}
const STEPS = [["SENT", "Sent", "Signed here and sent."], ["PENDING", "Queued", "Waiting for a reader."], ["PROPOSING", "First reader", "One Artificial Intelligence Agent fetches the page and answers."],
  ["COMMITTING", "Others check", "The others check its quotes on their own copy and read the page themselves."], ["REVEALING", "Answers revealed", "Each reader's agreement is opened."],
  ["ACCEPTED", "Agreed", "Most readers agreed."], ["FINALIZED", "Final", "The time to challenge it has passed."]];
const ORDER = STEPS.map((s) => s[0]);
const BAD = { UNDETERMINED: "The readers did not agree: nothing recorded.", CANCELED: "Cancelled.", LEADER_TIMEOUT: "The first reader did not answer in time.", VALIDATORS_TIMEOUT: "The other readers did not answer in time." };
function drawSteps(cur, failed) {
  const ol = $("steps"); ol.replaceChildren(); const at = ORDER.indexOf(cur);
  STEPS.forEach(([k, title, help], i) => { const li = el("li", failed && i === Math.max(at, 0) ? "failed" : i < at || (i === at && k === "FINALIZED") ? "done" : i === at ? "now" : ""); li.append(el("strong", null, title), el("span", null, help)); ol.append(li); });
}
function leaderAnswer(tx) {
  try {
    const lr = tx?.consensus_data?.leader_receipt; const r = (Array.isArray(lr) ? lr[0] : lr)?.result; if (!r) return null; const p = r.payload;
    if (r.status === "rollback") return { reverted: String(typeof p === "string" ? p : (p && p.readable) || "refused") };
    if (p && Array.isArray(p.raw)) return plain(abi.calldata.decode(new Uint8Array(p.raw)));
  } catch {}
  return null;
}
const EXPLAIN = { OK: "recorded", M_NO_ATTRIBUTION: "not recorded: the page blames no one", M_NOT_ABOUT: "not recorded: not about this attack", Q_SPEAKER: "not recorded: another government is speaking",
  I_INJECTION: "not recorded: the page addresses the Artificial Intelligence Agents", W_BEFORE_INCIDENT: "not recorded: dated before the attack", N_DUPLICATE: "not recorded again: the same statement is already on record",
  Q_HEDGED: "not recorded: the sentence says it is unlikely, only a possibility, or not the case", M_UNCLEAR: "not recorded: the readers could not tell",
  N_CAP: "not recorded: this government already has 50 statements on this incident (withdrawals are always recorded)", F_FETCH: "not recorded: the page could not be fetched",
  Q_INCIDENT: "not recorded: the quote does not name this attack or give its date", Q_NOT_ON_PAGE: "not recorded: a quoted sentence is not on the page",
  Q_DATE: "not recorded: no date with its year", Q_STATE: "not recorded: the blamed country is not named in that sentence",
  S_STATE: "not recorded: the readers named a country outside the list", W_FUTURE: "not recorded: dated in the future", F_EMPTY: "not recorded: the page was empty",
  F_TOO_LONG: "not recorded: the page is too long", S_SHAPE: "not recorded: the readers' answer was incomplete" };
let busy = false;
async function send(functionName, args, what) {
  if (busy) return null; if (!ADDRESS) { err("The try contract is not live yet."); return null; } if (!me) { err("Make the test account first."); return null; }
  busy = true; err(""); $("life").hidden = false; $("life-what").textContent = what; $("life-hash").replaceChildren(); $("life-votes").textContent = ""; $("life-note").textContent = "Signing in this browser…"; drawSteps("", false);
  let hash;
  try { const e = await me.client.estimateTransactionFees(); hash = await me.client.writeContract({ address: ADDRESS, functionName, args, value: 0n, fees: { distribution: e.distribution, feeValue: e.feeValue } }); }
  catch (e) { drawSteps("SENT", true); $("life-note").textContent = `Not sent (${short(e)}).`; busy = false; return null; }
  $("life-hash").append(el("span", null, "Transaction "), el("code", null, hash.slice(0, 18) + "…"), el("span", null, " · "), link(`${EXPLORER}/tx/${hash}`, "explorer"));
  let last = "SENT", fin = null; const t0 = Date.now(); drawSteps("SENT", false);
  while (Date.now() - t0 < 8 * 60000) {
    await sleep(3000); $("life-note").textContent = `Sent ${Math.round((Date.now() - t0) / 1000)} s ago.`;
    let tx; try { tx = await reader.getTransaction({ hash }); } catch { continue; }
    const st = String(tx?.statusName ?? tx?.status_name ?? "").toUpperCase();
    if (st && st !== last && ORDER.includes(st)) { last = st; drawSteps(st, false); }
    const noMaj = ["NO_MAJORITY", "MAJORITY_DISAGREE", "MAJORITY_TIMEOUT"].includes(String(tx?.resultName ?? tx?.result_name ?? "").toUpperCase());
    if ((st === "ACCEPTED" || st === "FINALIZED") && noMaj) { fin = { ok: false, st: "UNDETERMINED" }; break; }
    if (st === "ACCEPTED" || st === "FINALIZED") { fin = { ok: true, tx }; break; }
    if (BAD[st]) { fin = { ok: false, st }; break; }
  }
  busy = false;
  if (!fin) { $("life-note").textContent = "Not settled after eight minutes; check the explorer."; return null; }
  if (!fin.ok) { drawSteps(last, true); $("life-note").textContent = BAD[fin.st]; return null; }
  const v = Object.values(fin.tx?.consensus_data?.votes || {}); const voted = v.filter((x) => x !== "idle");
  if (voted.length) $("life-votes").textContent = `Artificial Intelligence Agents agreeing: ${voted.filter((x) => x === "agree").length} of ${voted.length}.`;
  const a = leaderAnswer(fin.tx);
  if (a && a.reverted) $("life-note").textContent = `Refused before anyone read it: ${a.reverted}`;
  else if (a && a.decision) {
    const s = a.statement;
    $("life-note").textContent = s ? `Recorded: ${s.gov in NAMES ? poss(s.gov) : s.gov} government ${s.verdict === "DECLINES" ? (s.retracts ? "withdraws its statement" : "declines to say who did it") : "says: " + (NAMES[s.state] || s.state || "criminals")}${s.likelihood.term !== "NONE" ? " (" + words(s.likelihood.term) + ")" : ""}.` : (EXPLAIN[a.code] || a.code);
  } else if (a && a.id) $("life-note").textContent = `Incident ${a.id} opened.`;
  else $("life-note").textContent = "Accepted.";
  return a;
}
async function myStatus() {
  if (!me) return err("Make the test account first.");
  try {
    const ss = await view("attribution_statuses", [incId(), 0]); const box = $("my-lamps"); box.replaceChildren();
    for (const [grp, m] of [["hit computers sit here", ss.location_states], ["its computers were not hit", ss.other_governments]]) {
      for (const [g, s] of Object.entries(m)) {
        const c = el("div", "lamp " + (s.status === "NO_STATEMENT" ? "off" : "on"));
        c.append(el("div", "lamp-h", `${cap(NAMES[g] || g)} · ${grp}`));
        const bt = s.likelihood.band_text || bandText(s.likelihood.scale, s.likelihood.term);
        const txt = { NO_STATEMENT: "No official statement recorded.", DECLINED: "Declines to say who did it.", WITHDRAWN: "Withdrew its statement.", ATTRIBUTED_TO_CRIMINALS: "Says: criminals.",
          CONTESTED: "Its statements of one day disagree (or one page was read two ways): no one is blamed from that day." }[s.status]
          || `Says: ${{ ATTRIBUTED_TO_STATE_DIRECTED_GROUP: "a group directed by " + s.attributed_state_name,
            ATTRIBUTED_TO_STATE_OR_STATE_DIRECTED_GROUP: s.attributed_state_name + " or a group it directs (its statements of one day differ on which)" }[s.status] || s.attributed_state_name}${s.likelihood.term !== "NONE" ? " (" + words(s.likelihood.term) + (bt ? ", " + bt : "") + ")" : ""}, statement of ${s.statement_date}.`;
        c.append(el("div", "lamp-b", txt)); box.append(c);
      }
    }
  } catch (e) { err(short(e)); }
}
const INCIDENT = { name: "Lantern Grid outage", names: ["Lantern Grid outage", "Lantern Grid", "Lantern Grid Company"], first_seen: "2026-11-03", location_states: ["CAL", "ORV"],
  description: "Control systems of the Lantern Grid Company, a power-grid operator, went offline in Calder and at its Orvanda substations." };
const PAGES = { g16: "gov/calder/gallery/g16.html", g07: "gov/lumen/gallery/g07.html", g01: "gov/calder/gallery/g01.html", g31: "lookalike/calder-gov/2026-11-12-lantern.html", g15: "gov/calder/gallery/g15.html" };
function wireTry() {
  if (!ADDRESS) $("try-off").hidden = false;
  else $("try-addr").replaceChildren(el("span", null, "Live contract on GenLayer Studio: "), link(`${EXPLORER}/address/${ADDRESS}`, ADDRESS));
  if (OTHER) { $("try-other").hidden = false; $("try-other").textContent = `This page is pointed at a contract that is not Brilliant Nodes' try contract (${ADDRESS}). Results come from that contract.`; }
  if (store.get("attributiondesk.key")) account();
  $("btn-acct").onclick = () => account();
  $("btn-fund").onclick = async () => { if (!me) return err("Make the test account first."); try { await faucet(); await sleep(1500); balance(); } catch (e) { err(short(e)); } };
  $("btn-inc").onclick = () => send("create_incident", [incId(), JSON.stringify(INCIDENT)], `Open incident ${incId()} (a copy of the Lantern Grid outage)`);
  document.querySelectorAll("button[data-g]").forEach((b) => { b.onclick = async () => { await send("read_statement", [incId(), `${BASE}/${PAGES[b.dataset.g]}`], `Read request: ${b.textContent}`); myStatus(); }; });
  $("btn-status").onclick = myStatus;
}

$("hero-call").innerHTML = "";
[["attribution_status(\"LANTERN\", \"CAL\", as_of)", "→ ATTRIBUTED_TO_STATE · Varn · \"almost certainly\" (about 95% to under 100%, UK yardstick) · statement of 12 Nov 2026"],
 ["attribution_status_issued(\"LANTERN\", \"ORV\", \"2026-11-15\")", "→ NO_STATEMENT (Orvanda's statement is dated 20 Nov 2026)"],
 ["attribution_status(\"LANTERN\", \"ORV\", 0)", "→ ATTRIBUTED_TO_STATE · Kestria · \"very likely\" (80% to 95%, US scale) · high confidence"],
 ["attribution_statuses(\"LANTERN\", 0)", "→ every country where hit computers sit, and every other government that spoke"]]
  .forEach(([a, b]) => { const d = el("div"); d.append(el("span", null, a + "  "), el("span", "dim", b)); $("hero-call").append(d); });
drawStory(); drawYard(); evidence(); wireTry();
