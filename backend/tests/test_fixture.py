import json
from pathlib import Path

from backend.ensemblelp.fixtures import load_fixture


def test_fixture_loader_is_canonical_fresh_and_byte_preserving():
    source = Path(__file__).resolve().parents[2] / "research/integrator/math-fixture.json"
    before = source.read_bytes()
    fixture = load_fixture()
    assert fixture == json.loads(before)
    fixture["bins"].append("mutated in memory")
    assert source.read_bytes() == before
    assert load_fixture()["bins"] == ["far-below", "below", "center", "above", "far-above"]
