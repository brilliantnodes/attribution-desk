"""The reading probe (contracts/eval/reading_probe.py) is built from the current contract and reads a given text
exactly as read_statement reads a fetched page."""
import subprocess

from .common import *  # noqa: F401,F403

PROBE = ROOT / "contracts" / "eval" / "reading_probe.py"


def test_probe_is_built_from_this_contract(tmp_path):
    if os.environ.get("AD_CONTRACT"):
        return  # a mutant run: the probe is built from the real file
    before = PROBE.read_text()
    subprocess.run([sys.executable, str(ROOT / "tools" / "make_probe.py")], check=True, capture_output=True)
    assert PROBE.read_text() == before


def test_probe_reads_like_the_contract(direct_vm, direct_deploy, E):
    direct_vm.warp(DEPLOY)
    p = direct_deploy(str(PROBE))
    direct_vm.mock_llm(PROMPT_RE, json.dumps(CAL_ANS))
    r = p.probe("k1", text_of(E, CAL_PAGE), "CAL", reg_json(), inc_json(), "2026-12-01")
    assert r["decision"] == "RECORD" and r["key"] == "k1" and r["likelihood"]["term"] == "ALMOST_CERTAIN"
    assert direct_vm.run_validator() is True
    direct_vm.clear_mocks()
    direct_vm.mock_llm(PROMPT_RE, json.dumps(ans(incident_match="CAMPAIGN")))
    assert direct_vm.run_validator() is False
