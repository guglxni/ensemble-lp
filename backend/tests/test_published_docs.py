from fastapi.testclient import TestClient

from backend.ensemblelp.api import app
from backend.ensemblelp.docs_pages import DOC_FILES


def test_footer_documents_are_served_from_this_host():
    client = TestClient(app)
    for key in DOC_FILES:
        response = client.get(f"/docs/{key}")
        assert response.status_code == 200, key
        assert "text/html" in response.headers["content-type"]
        assert "EnsembleLP" in response.text
        assert "synthetic studio" not in response.text.lower()

    missing = client.get("/docs/does-not-exist.md")
    assert missing.status_code == 404
    assert "Document not published." in missing.text


def test_judge_guide_and_live_system_describe_the_open_epoch():
    client = TestClient(app)
    judge = client.get("/docs/JUDGE_GUIDE.md")
    assert judge.status_code == 200
    assert "0x4619f77908B6377a993F5E90B5dEf07F9Af48040" in judge.text
    assert "0xb4904CF42970487C3fD53f7faA7546E6f2ecc040" in judge.text
    assert "0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040" in judge.text
    assert "2026-12-11" in judge.text
    assert "sample roster" in judge.text
    assert "has not closed or finalized epoch 2" in judge.text

    live = client.get("/docs/LIVE_SYSTEM.md")
    assert live.status_code == 200
    assert "0x86B17Bf9eA1029dE5974f7e460dAcf5860100553" in live.text
    assert "0x64369E7C77C64Ab8B90999B5147c4E0e6b9dF80c" in live.text
    assert "0x94b45f08B554e6522b75F8B0388f312981FeD7E7" in live.text
    assert "did not close or finalize epoch 2" in live.text
    assert "same page" in live.text
