"""The fictional world used by the tests, the trap gallery and the demo page. Every country, agency, company,
incident and statement here is invented. (Real governments appear only in eval/real-registry.json and the real-statement
set, for evaluation.)"""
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
