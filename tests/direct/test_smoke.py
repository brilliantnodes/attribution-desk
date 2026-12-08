"""Smoke: deploy, open an incident, record one statement, read it back through the views."""
from .common import *  # noqa: F401,F403


def test_record_and_status(env):
    r = read(env)
    assert r["decision"] == "RECORD", r
    st = r["statement"]
    assert (st["gov"], st["verdict"], st["state"], st["match"]) == ("CAL", "STATE", "VAR", "NAMED")
    assert st["likelihood"] == {"term": "ALMOST_CERTAIN", "scale": "PHIA", "band": [95, 100], "band_text": "about 95% to under 100%"}
    assert st["confidence"] == "NONE" and st["stated_as"] == "ASSESSMENT" and st["days_after_first_seen"] == 9
    s = env.c.attribution_status("LANTERN", "CAL", 0)
    assert s["status"] == "ATTRIBUTED_TO_STATE" and s["attributed_state"] == "VAR" and s["location_state"] is True
    assert env.c.attribution_status("LANTERN", "OST", 0)["status"] == "NO_STATEMENT"
    assert env.vm.run_validator() is True
