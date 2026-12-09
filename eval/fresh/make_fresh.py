#!/usr/bin/env python3
"""Build the fresh held-out set of real official statements (audit phase 3) from the Studio fetch probes
eval/records/fetch-probe-fresh{1..5}.json. Writes eval/fresh/: registry.json, incidents.json, set.json and texts/Fxx.txt
(each page's text exactly as Studio's validators fetched it). Run once, before any reading; the files are then hashed in
eval/fresh/FROZEN.json and committed before the labelling pass and before the single run.

    python tools/make_fresh.py
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "eval" / "fresh"
REAL = json.loads((ROOT / "eval" / "real-registry.json").read_text())

REGISTRY = {
    "name": "Attribution Desk fresh held-out registry (real governments)",
    "note": "For the fresh held-out evaluation of 8 Dec 2026 only. Official sources as listed; fetch mode per source as tested from Studio.",
    "governments": {
        "US": REAL["governments"]["US"],
        "UK": REAL["governments"]["UK"],
        "UA": REAL["governments"]["UA"],
        "DE": {"name": "Germany", "names": ["Germany", "Federal Republic of Germany", "German Government", "Federal Government of Germany",
                                            "Federal Foreign Office", "Auswärtiges Amt"],
               "scale": "NONE", "sources": [{"prefix": "https://www.auswaertiges-amt.de/en/newsroom/", "fetch": "get"}]},
        "CZ": {"name": "Czech Republic", "names": ["Czech Republic", "Czechia", "Government of the Czech Republic", "Czech Government",
                                                   "Ministry of Foreign Affairs of the Czech Republic", "Czech Ministry of Foreign Affairs",
                                                   "National Cyber and Information Security Agency", "NÚKIB", "NUKIB"],
               "scale": "NONE", "sources": [{"prefix": "https://mzv.gov.cz/jnp/en/", "fetch": "get"}, {"prefix": "https://nukib.gov.cz/en/", "fetch": "get"}]},
        "PL": {"name": "Poland", "names": ["Poland", "Republic of Poland", "Polish Government", "Government of Poland",
                                           "Ministry of Foreign Affairs of the Republic of Poland", "Polish Ministry of Foreign Affairs"],
               "scale": "NONE", "sources": [{"prefix": "https://www.gov.pl/web/diplomacy/", "fetch": "get"}]},
        "NL": {"name": "Netherlands", "names": ["Netherlands", "Kingdom of the Netherlands", "Nederland", "Dutch Government", "Nederlandse regering",
                                                "Ministerie van Defensie", "Ministry of Defence of the Netherlands", "AIVD", "MIVD"],
               "scale": "NONE", "sources": [{"prefix": "https://www.defensie.nl/nieuws/", "fetch": "get"}]},
        "AU": {"name": "Australia", "names": ["Australia", "Commonwealth of Australia", "Australian Government", "Government of Australia",
                                              "Minister for Home Affairs", "Australian Signals Directorate", "Australian Federal Police"],
               "scale": "NONE", "sources": [{"prefix": "https://minister.homeaffairs.gov.au/", "fetch": "get"}]},
        "SG": {"name": "Singapore", "names": ["Singapore", "Republic of Singapore", "Singapore Government", "Government of Singapore",
                                              "Ministry of Home Affairs", "Coordinating Minister for National Security", "Cyber Security Agency of Singapore"],
               "scale": "NONE", "sources": [{"prefix": "https://www.mha.gov.sg/media-room/", "fetch": "get"}]},
    },
    "states": REAL["states"],
}

INCIDENTS = {
    "CZMFA2025": {"name": "Czech Ministry of Foreign Affairs network compromise", "first_seen": "2022-01-01", "location_states": ["CZ"],
                  "names": ["Czech Ministry of Foreign Affairs network compromise", "Czech Ministry of Foreign Affairs", "Ministry of Foreign Affairs of the Czech Republic"],
                  "description": "Long-running intrusion into an unclassified network of the Czech foreign ministry, active from 2022 and disclosed on 28 May 2025."},
    "OUTLOOK2023": {"name": "2023 Outlook vulnerability attacks on Czech and German institutions", "first_seen": "2023-03-14", "location_states": ["CZ", "DE"],
                    "names": ["Outlook vulnerability attacks of 2023", "vulnerability in Microsoft Outlook", "CVE-2023-23397", "SPD email compromise"],
                    "description": "Intrusions into Czech institutions and German party email accounts through a Microsoft Outlook flaw patched on 14 March 2023."},
    "NLPOLICE2024": {"name": "Dutch police data breach (September 2024)", "first_seen": "2024-09-27", "location_states": ["NL"],
                     "names": ["Dutch police data breach", "politie", "Dutch police", "Nationale Politie"],
                     "description": "Work contact details of Dutch police staff were stolen in a breach discovered in late September 2024."},
    "BUNDESTAG2015": {"name": "German Bundestag hack (2015)", "first_seen": "2015-05-08", "location_states": ["DE"],
                      "names": ["German Bundestag hack", "hacker attack on the German Bundestag", "Bundestag"],
                      "description": "Intrusion into the German parliament's computer network in April and May 2015."},
    "MEDIBANK2022": {"name": "Medibank Private breach (2022)", "first_seen": "2022-10-12", "location_states": ["AU"],
                     "names": ["Medibank", "Medibank Private", "Medibank Private network"],
                     "description": "Theft and publication of 9.7 million customer records of an Australian health insurer from October 2022."},
    "SALTTYPHOON2024": {"name": "Salt Typhoon telecommunications compromise", "first_seen": "2024-09-25", "location_states": ["US"],
                        "names": ["Salt Typhoon", "Salt Typhoon telecommunications compromise", "US telecommunications networks compromise"],
                        "description": "Intrusions into the networks of several US telecommunications companies, reported from late September 2024."},
    "UNC3886SG2025": {"name": "UNC3886 attack on Singapore's critical infrastructure", "first_seen": "2025-07-18", "location_states": ["SG"],
                      "names": ["UNC3886", "UNC3886 attack on Singapore's critical infrastructure", "attack on Singapore's critical information infrastructure"],
                      "description": "Ongoing attack on Singapore's critical information infrastructure, disclosed by the government on 18 July 2025."},
    "WHISPERGATE2022": {"name": "WhisperGate wiper attacks on Ukraine", "first_seen": "2022-01-13", "location_states": ["UA"],
                        "names": ["WhisperGate", "WhisperGate attack", "WhisperGate campaign"],
                        "description": "Destructive malware disguised as ransomware that wiped Ukrainian government systems from 13 January 2022."},
}

ITEMS = [  # id, government, incident, url, fetch mode; F14 and F15 pair a statement with a different incident
    ("F01", "CZ", "CZMFA2025", "https://mzv.gov.cz/jnp/en/issues_and_press/press_releases/statement_by_the_government_of_the_czech.html", "get"),
    ("F02", "CZ", "CZMFA2025", "https://nukib.gov.cz/en/infoservis-en/news/2263-the-czech-government-has-publicly-attributed-cyberattacks-to-china-actor-apt31-linked-to-the-chinese-ministry-of-state-security-has-targeted-the-infrastructure-of-the-czech-ministry-of-foreign-affairs", "get"),
    ("F03", "CZ", "OUTLOOK2023", "https://mzv.gov.cz/jnp/en/issues_and_press/press_releases/statement_of_the_mfa_on_the_cyberattacks.html", "get"),
    ("F04", "PL", "OUTLOOK2023", "https://www.gov.pl/web/diplomacy/statement-on-the-malicious-behavior-of-the-russian-federation-in-cyberspace", "get"),
    ("F05", "NL", "NLPOLICE2024", "https://www.defensie.nl/nieuws/20250527-onbekende-russische-groep-achter-hacks-nederlandse-doelen", "get"),
    ("F06", "DE", "BUNDESTAG2015", "https://www.auswaertiges-amt.de/en/newsroom/news/hacker-attack-bundestag/2345580", "get"),
    ("F07", "UK", "MEDIBANK2022", "https://www.gov.uk/government/news/uk-and-allies-sanctions-russian-cyber-hacker", "get"),
    ("F08", "AU", "MEDIBANK2022", "https://minister.homeaffairs.gov.au/ClareONeil/Pages/cyber-sanctions-in-response-to-medibank-private-cyber-attack.aspx", "get"),
    ("F09", "US", "SALTTYPHOON2024", "https://www.cisa.gov/news-events/news/joint-statement-fbi-and-cisa-prc-activity-targeting-telecommunications", "get"),
    ("F10", "US", "SALTTYPHOON2024", "https://www.cisa.gov/news-events/news/joint-statement-fbi-and-cisa-peoples-republic-china-prc-targeting-commercial-telecommunications", "get"),
    ("F11", "SG", "UNC3886SG2025", "https://www.mha.gov.sg/media-room/newsroom/csa-10th-anniversary-dinner-the-next-10-years-securing-our-cyberspace-and-digital-future/", "get"),
    ("F12", "SG", "UNC3886SG2025", "https://www.mha.gov.sg/media-room/newsroom/transcript-of-media-doorstop-on-cybersecurity-incident-by-mr-k-shanmugam-coordinating-minister-for-national-security-and-minister-for-home-affairs-on-the-sidelines-of-a-community-event-in-chong-pang/", "get"),
    ("F13", "US", "WHISPERGATE2022", "https://www.justice.gov/opa/pr/five-russian-gru-officers-and-one-civilian-charged-conspiring-hack-ukrainian-government", "render"),
    ("F14", "CZ", "OUTLOOK2023", "https://mzv.gov.cz/jnp/en/issues_and_press/press_releases/statement_by_the_government_of_the_czech.html", "get"),
    ("F15", "UK", "WHISPERGATE2022", "https://www.gov.uk/government/news/uk-and-allies-sanctions-russian-cyber-hacker", "get"),
]

DROPPED = [  # candidates found before freezing that Studio's validators could not read (fetch probes fresh1-fresh5)
    ("https://www.foreignminister.gov.au/minister/penny-wong/media-release/cyber-sanctions-response-medibank-private-cyber-attack", "SENDING_REQUEST (no connection from Studio)"),
    ("https://www.foreignminister.gov.au/minister/penny-wong/media-release/further-cyber-sanctions-response-medibank-private-cyberattack", "SENDING_REQUEST"),
    ("https://www.cyber.gov.au/about-us/view-all-content/news-and-media/cyber-sanction-imposed-russian-cybercriminal-2022-medibank-private-compromise", "SENDING_REQUEST"),
    ("https://www.asd.gov.au/news/2024-01-23-cyber-sanction-imposed-russian-cybercriminal-2022-medibank-private-compromise", "SENDING_REQUEST"),
    ("https://www.minister.defence.gov.au/media-releases/2024-01-23/cyber-sanction-response-medibank-private-cyber-attack", "SENDING_REQUEST"),
    ("https://www.bmi.bund.de/SharedDocs/kurzmeldungen/EN/2024/05/schutzmassnahmen-cyberangriffe-en.html", "HTTP 400 (access refused)"),
    ("https://ssu.gov.ua/en/novyny/sbu-identyfikuvala-khakeriv-rosiiskoho-hru-yaki-atakuvaly-kyivstar-i-peredast-materialy-spravy-v-haahu-illia-vitiuk", "HTTP 403"),
    ("https://ssu.gov.ua/en/novyny/sbu-dopomohla-vidbyty-novi-kiberataky-rf-na-kyivstar-illia-vitiuk", "HTTP 403"),
    ("https://www.ncsc.govt.nz/news/ncscs-response-to-the-pco-and-parliamentary-service-cyber-incident", "HTTP 404 (also without www)"),
    ("https://www.gcsb.govt.nz/news/ncscs-response-to-the-pco-and-parliamentary-service-cyber-incident", "empty page (get and render)"),
    ("https://www.defensie.nl/actueel/nieuws/2025/05/27/onbekende-russische-groep-achter-hacks-nederlandse-doelen", "HTTP 404; the same page at /nieuws/20250527-... was used"),
]


def main():
    runs = {}
    for k in range(1, 6):
        p = ROOT / "eval" / "records" / f"fetch-probe-fresh{k}.json"
        for r in json.loads(p.read_text())["runs"]:
            res = r["result"] if isinstance(r["result"], dict) else {}
            if res.get("ok"):
                runs[(r["url"], r["mode"])] = (p.name, r)
    items = []
    for fid, gov, inc, url, mode in ITEMS:
        rec, r = runs[(url, mode)]
        text = r["result"]["text"]
        f = OUT / "texts" / f"{fid}.txt"
        f.write_text(text)
        items.append({"id": fid, "gov": gov, "url": url, "incident": inc, "fetch": mode, "text_file": f"eval/fresh/texts/{fid}.txt",
                      "text_sha256": hashlib.sha256(text.encode()).hexdigest(), "fetched_on_studio": f"eval/records/{rec}", "fetch_tx": r["tx"],
                      "chars": len(text), "pair": "statement paired with a different incident" if fid in ("F14", "F15") else ""})
    (OUT / "registry.json").write_text(json.dumps(REGISTRY, indent=1, ensure_ascii=False) + "\n")
    (OUT / "incidents.json").write_text(json.dumps(INCIDENTS, indent=1, ensure_ascii=False) + "\n")
    (OUT / "set.json").write_text(json.dumps({"note": "Fresh held-out real official statements, collected on 8 Dec 2026 after amendment 3, none seen in any earlier run. "
                                              "Text exactly as Studio validators fetched it. F14 and F15 pair a statement with a different incident.",
                                              "items": items, "dropped_before_freezing": [{"url": u, "why": w} for u, w in DROPPED]},
                                             indent=1, ensure_ascii=False) + "\n")
    print(len(items), "items written")


if __name__ == "__main__":
    main()
