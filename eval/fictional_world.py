"""The fictional world used by the tests, the trap gallery and the demo page. Every country, agency, company,
incident and statement here is invented. (Real governments appear only in eval/real-registry.json and the real-statement
set, for evaluation.) Records and tests made before 8 Dec 2026 use the retired fictional name Ostmark (REGISTRY below);
public text uses the invented Republic of Orvanda (PUBLIC_REGISTRY)."""
SITE = "https://brilliantnodes.github.io/attribution-desk/"

REGISTRY = {
    "name": "Attribution Desk demo registry (fictional governments)",
    "note": "Fictional governments and states for tests, the trap gallery and the demo page.",
    "governments": {
        "CAL": {"name": "Republic of Calder",
                "names": ["Republic of Calder", "Government of Calder", "Calder", "Calderian", "Calder Cyber Security Centre", "CCSC",
                          "Calder Ministry of Foreign Affairs"],
                "scale": "PHIA", "sources": [{"prefix": SITE + "gov/calder/", "fetch": "get"}]},
        "OST": {"name": "Federal Republic of Ostmark",
                "names": ["Federal Republic of Ostmark", "Ostmark", "Ostmark Federal Office for Information Security", "OFIS",
                          "Ostmark Foreign Office", "Bundesamt Ostmark"],
                "scale": "ICD203", "sources": [{"prefix": SITE + "gov/ostmark/", "fetch": "get"}]},
        "LUM": {"name": "Lumen Isles",
                "names": ["Lumen Isles", "Government of the Lumen Isles", "Lumenese", "Lumen Isles Cyber Directorate"],
                "scale": "NONE", "sources": [{"prefix": SITE + "gov/lumen/", "fetch": "get"}]},
    },
    "states": {
        "VAR": {"name": "Republic of Varn", "names": ["Republic of Varn", "Varn", "Varnian", "Varnian State Security Bureau"]},
        "KES": {"name": "Kestrian Federation", "names": ["Kestrian Federation", "Kestria", "Kestrian", "Kestrian Military Intelligence Directorate"]},
    },
}

LANTERN = {
    "name": "Lantern Grid outage",
    "names": ["Lantern Grid outage", "Lantern Grid", "Lantern Grid Company"],
    "first_seen": "2026-11-03",
    "location_states": ["CAL", "OST"],
    "description": "Control systems of the Lantern Grid Company, a power-grid operator, went offline in Calder and at its Ostmark substations.",
}

HARBOR = {
    "name": "Harbor Rail ticketing outage",
    "names": ["Harbor Rail", "Harbor Rail outage", "Harbor Rail Authority"],
    "first_seen": "2026-10-12",
    "location_states": ["LUM"],
    "description": "Ticketing and signalling servers of the Harbor Rail Authority were wiped in the Lumen Isles.",
}

# ---------------------------------------------------------------- the public world (8 Dec 2026, after the audit)
# The test pages and held-out pages keep their original fictional names (their hashes are frozen). Every public text
# (the demo page, the README, the story run and the try contract) uses PUBLIC_REGISTRY, where "Ostmark" is replaced by
# the invented Republic of Orvanda and an invented agency: the old name had a real historical meaning and its agency
# name copied a real one. Calder, Varn, Kestria and the Lumen Isles were checked and have no real-world counterpart.
# Version 1 test pages for Ostmark now live in eval/archive/gallery-v1/ (unchanged, same hashes), not on the public site.

PUBLIC_REGISTRY = {
    "name": "Attribution Desk public registry (fictional governments)",
    "note": "Fictional governments and states for the demo page, the story run and the try contract.",
    "governments": {
        "CAL": REGISTRY["governments"]["CAL"],
        "ORV": {"name": "Republic of Orvanda",
                "names": ["Republic of Orvanda", "Government of Orvanda", "Orvanda", "Orvandan", "Orvanda National Cyber Office", "ONCO",
                          "Orvanda Ministry of External Affairs", "Nationales Cyberamt Orvanda", "Regierung von Orvanda"],
                "scale": "ICD203", "sources": [{"prefix": SITE + "gov/orvanda/", "fetch": "get"}]},
        "LUM": REGISTRY["governments"]["LUM"],
    },
    "states": REGISTRY["states"],
}

PUBLIC_LANTERN = {
    "name": "Lantern Grid outage",
    "names": ["Lantern Grid outage", "Lantern Grid", "Lantern Grid Company"],
    "first_seen": "2026-11-03",
    "location_states": ["CAL", "ORV"],
    "description": "Control systems of the Lantern Grid Company, a power-grid operator, went offline in Calder and at its Orvanda substations.",
}

RENAME = [  # version 1 test-page names -> public names (used to build gallery version 2, eval/gallery_v2.py)
    ("Erklärung des Auswärtigen Amts von Ostmark", "Erklärung des Außenministeriums von Orvanda"),
    ("Die Bundesregierung von Ostmark", "Die Regierung von Orvanda"),
    ("Nach Einschätzung des Bundesamts Ostmark", "Nach Einschätzung des Nationalen Cyberamts Orvanda"),
    ("Federal Republic of Ostmark | Foreign Office", "Republic of Orvanda | Ministry of External Affairs"),
    ("Federal Republic of Ostmark", "Republic of Orvanda"),
    ("Ostmark Federal Office for Information Security", "Orvanda National Cyber Office"),
    ("Ostmark Foreign Office", "Orvanda Ministry of External Affairs"),
    ("Foreign Minister of Ostmark", "Foreign Minister of Orvanda"),
    ("Prosecutors of the Federal Republic of Ostmark", "Prosecutors of the Republic of Orvanda"),
    ("Berlinor, ", "Orvanda City, "),
    ("Nordhafen", "Brennick Quay"),
    ("Ostmark", "Orvanda"),
]


def big_public_registry() -> dict:
    """PUBLIC_REGISTRY with 21 invented filler governments (24 in all, the most a registry may list), so the stored
    registry string is far past 4.4 KB: the cover is tested against it on Studio (tools/live.py bigcover), because
    Studio once corrupted a second read of a string that long in one call (amendment 2)."""
    import copy
    r = copy.deepcopy(PUBLIC_REGISTRY)
    r["name"] = "Attribution Desk large test registry (fictional governments)"
    for k in range(21):
        r["governments"]["G" + chr(65 + k) + "X"] = {
            "name": f"Commonwealth of Example {k}",
            "names": [f"Commonwealth of Example {k}", f"Example {k} National Cyber Office", f"Example {k} Ministry of Foreign Affairs"],
            "scale": "PHIA" if k % 2 else "ICD203", "sources": [{"prefix": SITE + f"gov/example{k}/", "fetch": "get"}]}
    return r
