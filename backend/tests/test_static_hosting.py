import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.ensemblelp.api import app, mount_frontend


def _hosted_app(tmp_path):
    (tmp_path / "index.html").write_text("<!doctype html><title>EnsembleLP</title>", encoding="utf-8")
    (tmp_path / "release.json").write_text('{"revision":"test"}', encoding="utf-8")
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "app.js").write_text("console.log(1)", encoding="utf-8")
    hosted = FastAPI()

    @hosted.get("/api/v1/health")
    def health():
        return {"status": "ok"}

    mount_frontend(hosted, tmp_path)
    return TestClient(hosted)


def test_hosted_serves_frontend_and_api_same_origin(tmp_path):
    client = _hosted_app(tmp_path)
    assert client.get("/api/v1/health").json() == {"status": "ok"}
    root = client.get("/")
    assert root.status_code == 200 and "EnsembleLP" in root.text
    assert client.get("/assets/app.js").status_code == 200


def test_hosted_revalidates_the_entrypoint_and_release_marker(tmp_path):
    client = _hosted_app(tmp_path)
    for path in ("/", "/index.html", "/release.json"):
        response = client.get(path)
        assert response.status_code == 200
        assert response.headers["cache-control"] == "no-cache"
        unchanged = client.get(path, headers={"If-None-Match": response.headers["etag"]})
        assert unchanged.status_code == 304
        assert unchanged.headers["cache-control"] == "no-cache"
    assert "cache-control" not in client.get("/assets/app.js").headers


def test_hosted_sets_security_headers_and_no_cors(tmp_path):
    client = _hosted_app(tmp_path)
    response = client.get("/", headers={"Origin": "https://evil.example"})
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    policy = response.headers["content-security-policy"]
    assert "frame-ancestors 'none'" in policy
    for origin in ("https://sepolia.base.org", "https://sepolia.unichain.org", "https://ethereum-sepolia-rpc.publicnode.com"):
        assert origin in policy
    assert "access-control-allow-origin" not in response.headers


def test_hosted_unknown_api_path_is_404_not_html(tmp_path):
    client = _hosted_app(tmp_path)
    response = client.get("/api/v1/nope")
    assert response.status_code == 404
    assert "<html" not in response.text.lower()


def test_hosted_rejects_missing_frontend_build(tmp_path):
    with pytest.raises(RuntimeError):
        mount_frontend(FastAPI(), tmp_path)


def test_default_app_has_no_static_mount_or_cors():
    assert all(getattr(route, "name", "") != "frontend" for route in app.routes)
    response = TestClient(app).get("/api/v1/health", headers={"Origin": "https://evil.example"})
    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers
