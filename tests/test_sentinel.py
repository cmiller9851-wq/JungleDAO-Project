import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from crane_clean_energy_sentinel import CraneCleanEnergySentinel

def test_no_scope_vars_no_grid_claim(monkeypatch):
    monkeypatch.delenv("CRANE_TEST_VAR", raising=False)
    out = CraneCleanEnergySentinel(("CRANE_TEST_VAR",)).evaluate_baseload_state()
    assert out["sentinel_status"] == "NO_SCOPE_VARS_PRESENT"
    assert out["scope_missing"] == ["CRANE_TEST_VAR"]
    assert "not a live grid measurement" in out["capacity_note"]
    assert "SYNCHRONIZED_GRID_ACTIVE" not in str(out)

def test_scope_attested_when_present(monkeypatch):
    monkeypatch.setenv("CRANE_TEST_VAR", "x")
    out = CraneCleanEnergySentinel(("CRANE_TEST_VAR",)).evaluate_baseload_state()
    assert out["sentinel_status"] == "ENV_SCOPE_ATTESTED"
    assert out["scope_present"] == ["CRANE_TEST_VAR"]
    assert len(out["algebraic_proof_root"]) == 64
