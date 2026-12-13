from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from fundspace.api_server import app
from fundspace.storage import core
from fundspace.storage.migration import migrate


@pytest.fixture
def local_api(tmp_path, monkeypatch):
    monkeypatch.setattr(core, "ROOT", tmp_path)
    migrate(tmp_path)
    with TestClient(app, base_url="http://127.0.0.1", headers={"origin":"http://127.0.0.1"}) as client:
        yield client, tmp_path


def test_local_api_health_and_origin_guard(local_api):
    client, _ = local_api
    health = client.get("/api/health")
    assert health.json()["storage"] == "SQLite"
    assert health.headers["content-security-policy"].startswith("default-src 'self'")
    assert client.get("/").status_code == 200
    denied = client.post("/api/research-count", headers={"origin": "https://example.com"}, json={})
    assert denied.status_code == 403
    assert client.post("/api/research-count", headers={"origin":"null"}, json={}).status_code == 403
    assert client.post("/api/research-count", json={}).status_code == 422
    with pytest.raises(RuntimeError, match="Fundspace läuft bereits"):
        with TestClient(app, base_url="http://127.0.0.1"):
            pass


def test_count_validation_uses_confirmed_selection(local_api, monkeypatch):
    client, _ = local_api
    towns = [{"bfsId": 3340, "name": "Thun", "canton": "BE"}]
    forms = [{"uid": "0106", "name": {"de": "Verein"}}]
    core.save(core.ROOT / "catalogs.json", {"towns":towns,"forms":forms})
    from fundspace.services import request_control
    called = []
    monkeypatch.setattr("fundspace.api_server.sources.count", lambda t, f: called.append(request_control.interval()) or 7)
    result = client.post("/api/research-count", json={"towns": towns, "forms": forms,
                                                          "request_config":{"mode":"custom","custom_seconds":22}})
    assert result.status_code == 200
    assert result.json()["count"] == 7
    assert called == [22]
    assert result.json()["confirmation"]


def test_create_research_checks_catalog_and_starts_manually(local_api, monkeypatch):
    client, root = local_api
    towns = [{"bfsId": 3340, "name": "Thun", "canton": "BE"}]
    forms = [{"uid": "0106", "name": {"de": "Verein"}}]
    core.save(root / "catalogs.json", {"towns": towns, "forms": forms})
    started = []
    monkeypatch.setattr("fundspace.api_server._launch_import", lambda path: started.append(path))
    monkeypatch.setattr("fundspace.api_server._COUNT_CONFIRMATIONS", {})
    from fundspace.api_server import _selection_signature
    signature = _selection_signature(towns, forms, {"mode":"gentle","custom_seconds":15})
    from time import monotonic
    confirmation = "c" * 32
    from fundspace.api_server import _COUNT_CONFIRMATIONS
    _COUNT_CONFIRMATIONS[confirmation] = (signature, 7, monotonic() + 60)
    body = {"towns": towns, "forms": forms, "count": 7, "limit": 5,
            "confirmation":confirmation, "request_config": {"mode": "gentle", "custom_seconds": 15}}
    response = client.post("/api/researches", json=body)
    assert response.status_code == 200
    assert len(started) == 1
    assert client.get("/api/researches").json()[0]["title"] == "Thun"
    stale = {**body, "confirmation":"d" * 32}
    _COUNT_CONFIRMATIONS[stale["confirmation"]] = (signature, 8, monotonic() + 60)
    assert client.post("/api/researches", json=stale).status_code == 409
    assert client.post("/api/researches", json=body).status_code == 409


def test_manual_record_and_export_have_six_columns(local_api, monkeypatch):
    client, root = local_api
    path = core.new_job({"manual": True})
    job_id = path.name
    assert client.post(f"/api/researches/{job_id}/organizations",
                       json={"name":"Probe","form":"Verein","town":"Thun","purpose":"Kultur","source":"synthetisch"}).status_code == 200
    monkeypatch.setattr("fundspace.api_server._WORKER", {"thread":None,"stop":None,"job":None,"error":None})
    rows = client.get(f"/api/researches/{job_id}/results").json()
    assert rows["total"] == 1
    assert rows["rows"][0]["Organisation"] == "Probe"
    exported = client.get(f"/api/researches/{job_id}/export")
    assert exported.status_code == 200
    from io import BytesIO
    from openpyxl import load_workbook
    sheet = load_workbook(BytesIO(exported.content)).active
    assert sheet.max_column == 6
    assert sheet.cell(1, 1).value == "Organisation"


def test_profile_pdf_create_and_update_preserve_profile_identity(local_api, monkeypatch):
    client, _ = local_api
    monkeypatch.setattr("fundspace.api_server.ai.pdf_text", lambda data: "Synthetischer Profiltext")
    created = client.post("/api/profiles", data={"name":"Verein A"},
                          files={"file":("profil.pdf",b"synthetisches PDF", "application/pdf")})
    assert created.status_code == 200
    profile = created.json()
    updated = client.put(f"/api/profiles/{profile['id']}", data={"name":"Verein A neu"},
                         files={"file":("profil-neu.pdf",b"neue synthetische PDF", "application/pdf")})
    assert updated.status_code == 200
    assert updated.json()["id"] == profile["id"]
    assert updated.json()["version"] != profile["version"]
    assert client.get("/api/profiles").json()[0]["name"] == "Verein A neu"
