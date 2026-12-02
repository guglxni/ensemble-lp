import json
from pathlib import Path


def load_fixture() -> dict:
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


FIXTURE_PATH = Path(__file__).resolve().parents[2] / "research/integrator/math-fixture.json"
