
import pytest
from fastapi.testclient import TestClient

from fundspace.api_server import app
from fundspace.storage import core
from fundspace.storage.migration import migrate


@pytest.fixture
def local_api(tmp_path, monkeypatch):
    monkeypatch.setattr("fundspace.platform_support.require_windows", lambda: None)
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
    summary = client.get("/api/researches").json()[0]
    assert summary["title"] == "Thun"
    assert summary["towns"] == towns
    assert summary["forms"] == forms
    assert summary["interval_seconds"] == 10
    assert summary["all_forms"] is False
    assert summary["estimated_total"] == 7
    assert summary["limit"] == 5
    stale = {**body, "confirmation":"d" * 32}
    _COUNT_CONFIRMATIONS[stale["confirmation"]] = (signature, 8, monotonic() + 60)
    assert client.post("/api/researches", json=stale).status_code == 409
    assert client.post("/api/researches", json=body).status_code == 409


def test_running_research_after_server_restart_requires_manual_resume(local_api, monkeypatch):
    client, _ = local_api
    path = core.new_job({"manual":False, "limit":5, "request_config":{"mode":"gentle","custom_seconds":15},
                         "towns":[{"bfsId":3340,"name":"Thun","canton":"BE"}],
                         "forms":[{"uid":"0106","name":{"de":"Verein"}}]})
    state = core.state(path)
    state["status"] = "Läuft"
    core.persist(path, state)
    started = []
    monkeypatch.setattr("fundspace.api_server._launch_import", lambda current: started.append(current))
    assert client.get(f"/api/researches/{path.name}").json()["status"] == "Unterbrochen"
    resumed = client.post(f"/api/researches/{path.name}/resume")
    assert resumed.status_code == 200
    assert started == [path]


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


def test_existing_multi_pdf_profile_can_select_one_without_losing_history(local_api):
    import hashlib

    client, root = local_api
    contents = [b'Kultur fuer Kinder', b'Bildung fuer Familien']
    uploads = {hashlib.sha256(data).hexdigest(): data for data in contents}
    documents = [
        {'id': digest, 'name': f'{i}.pdf', 'text': data.decode()}
        for i, (digest, data) in enumerate(uploads.items())
    ]
    old = {'id': 'verein', 'name': 'Testverein', 'version': 'multi',
           'text': 'Gemeinsamer Text', 'documents': documents}
    core.save_profile_documents(old, uploads, expected=None)
    assert client.get('/api/profiles').json()[0]['assessment_problem']
    response = client.post('/api/profiles/verein/assessment-pdf', json={
        'document_id': documents[0]['id'], 'expected_version': old['version'],
    })
    assert response.status_code == 200, response.text
    assert response.json()['assessment_problem'] is None
    active = core.profiles()['verein']
    assert active['documents'] == documents[:1]
    assert contents[1].decode() not in active['text']
    assert core.store().profile_versions('verein')[old['version']] == old
    for digest, data in uploads.items():
        assert (root / 'profiles' / 'verein' / (digest + '.pdf')).read_bytes() == data


def test_profile_upload_refuses_multiple_or_overlong_pdfs(local_api, monkeypatch):
    client, _ = local_api
    monkeypatch.setattr("fundspace.api_server.ai.pdf_text", lambda data: data.decode())
    response = client.post('/api/profiles', data={'name': 'Testverein'}, files=[
        ('file', ('eins.pdf', b'Kultur', 'application/pdf')),
        ('file', ('zwei.pdf', b'Bildung', 'application/pdf')),
    ])
    assert response.status_code == 422
    assert 'genau ein' in response.json()['detail']
    response = client.post('/api/profiles', data={'name': 'Testverein'}, files={
        'file': ('lang.pdf', b'A' * 17000, 'application/pdf'),
    })
    assert response.status_code == 422
    assert 'kürzere Fassung' in response.json()['detail']
    assert core.profiles() == {}


def test_assessment_preview_and_summary_are_read_only(local_api, monkeypatch):
    client, _ = local_api
    path = core.new_job({"manual": True})
    profile = {"id":"profile-id", "name":"Verein", "version":"v1", "text":"synthetisch"}
    snapshot = {"records":{"a":{}, "b":{}}, "status":"Abgeschlossen", "_revision":1}
    monkeypatch.setattr(core, "profiles", lambda: {profile["id"]:profile})
    monkeypatch.setattr(core, "state", lambda _: snapshot)
    monkeypatch.setattr(core, "active_model", lambda: {"provider":"openai", "name":"test-model", "digest":None})
    monkeypatch.setattr("fundspace.api_server.assessment_view.keys", lambda *_: [str(i) for i in range(12)])
    monkeypatch.setattr("fundspace.api_server.assessment_view.counts", lambda *_: {
        "suitable":1,"review":0,"excluded":0,"unrated":1,"stale":0,"failed":0})
    preview = client.get(f"/api/assessments/preview?job_id={path.name}&profile_id=profile-id&mode=Alle Organisationen")
    assert preview.status_code == 200
    assert preview.json()["to_process"] == 10
    assert preview.json()["not_sent"] == 2
    summary = client.get(f"/api/researches/{path.name}/assessment-summary?profile_id=profile-id")
    assert summary.status_code == 200
    assert summary.json()["total"] == 2
    assert summary.json()["counts"]["unrated"] == 1


def test_openai_access_check_is_explicit_and_uses_service(local_api, monkeypatch):
    client, _ = local_api
    checked = []
    monkeypatch.setattr("fundspace.api_server.openai_api.check_connection", lambda: checked.append(True))
    response = client.post("/api/settings/openai-check")
    assert response.status_code == 200
    assert response.json()["model"]
    assert checked == [True]


def test_local_assessment_binds_preview_and_resolves_model(local_api, monkeypatch):
    from fundspace import api_server as api

    client, _ = local_api
    path = core.new_job({"manual": True})
    core.manual(path, "Test", "Verein", "Ort", "Sport", "Test")
    profile = {"id": "club", "version": "v1", "text": "Testprofil"}
    monkeypatch.setattr(core, "profiles", lambda: {"club": profile})
    monkeypatch.setattr(api, "_AI_WORKER", {})
    calls = []
    verified = {"name": core.DEFAULT_MODEL, "digest": "test-digest"}
    monkeypatch.setattr(api.ai, "model_info", lambda: verified)
    monkeypatch.setattr(api.ai, "run_batch", lambda *args: calls.append(args[4]) or 0)
    selection = {"job_id": path.name, "profile_id": "club", "mode": "Alle Organisationen"}

    def preview():
        response = client.get("/api/assessments/preview", params=selection)
        assert response.status_code == 200
        return response.json()

    first = preview()
    assert first["provider"] == "ollama" and first["to_process"] == 1
    profile["version"] = "v2"
    assert client.post("/api/assessments", json={**selection, "confirmation": first["confirmation"]}).status_code == 409
    second = preview()
    core.manual(path, "Weitere", "Verein", "Ort", "Musik", "Test")
    assert client.post("/api/assessments", json={**selection, "confirmation": second["confirmation"]}).status_code == 409
    assert calls == []
    result = client.post("/api/assessments", json={**selection, "confirmation": preview()["confirmation"]})
    assert result.status_code == 200 and result.json()["count"] == 2
    api._AI_WORKER["thread"].join(timeout=3)
    assert calls == [verified]
    assert not api._AI_WORKER_LOCK.locked()


def test_busy_worker_rejects_new_job_before_creation(local_api, monkeypatch):
    from fundspace import api_server as api

    client, _ = local_api
    with api._AI_WORKER_LOCK:
        assert client.post("/api/researches", json={}).status_code == 409
    assert client.get("/api/researches").json() == []


@pytest.mark.parametrize("status", ["Limit erreicht", "Abgeschlossen"])
def test_partial_flag_matches_download(local_api, status):
    client, _ = local_api
    path = core.new_job({"towns": [{"name": "Test"}], "limit": 1, "estimated_total": 2})
    state = core.state(path)
    state["status"] = status
    core.checkpoint(path, state)
    assert client.get("/api/researches").json()[0]["partial"]
    assert client.get(f"/api/researches/{path.name}/results").json()["partial"]
    download = client.get(f"/api/researches/{path.name}/export")
    assert "_Teilstand.xlsx" in download.headers["content-disposition"]


def test_research_archive_round_trip(local_api):
    client, _ = local_api
    job_id = "a" * 32
    store = core.store()
    store.create_research(job_id, {"towns": [], "limit": 3}, {"status": "Limit erreicht", "records": {}})
    pending_id = "b" * 32
    store.create_research(pending_id, {"towns": []}, {"status": "Pausiert", "records": {}})
    endpoint = f"/api/researches/{job_id}/archive"

    assert client.post(endpoint, json={"archived": "true"}).status_code == 422
    assert client.post(f"/api/researches/{pending_id}/archive", json={"archived": True}).status_code == 409
    assert client.post(endpoint, json={"archived": True}).json() == {"archived": True}
    archived = next(row for row in client.get("/api/researches").json() if row["id"] == job_id)
    assert archived["archived"] is True
    assert archived["interval_seconds"] == 10
    assert archived["status"] == "Downloadlimit erreicht"
    assert client.get(f"/api/researches/{job_id}").json()["parameters"]["limit"] == 3

    assert client.post(endpoint, json={"archived": False}).json() == {"archived": False}
    restored = next(row for row in client.get("/api/researches").json() if row["id"] == job_id)
    assert restored["archived"] is False
