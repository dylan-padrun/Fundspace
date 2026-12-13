from fastapi.testclient import TestClient
from api import app as module
from api.app import app
import pytest

@pytest.fixture(autouse=True)
def reset_worker():
    module.running=False
    module.jobs["sample"]["status"]="Pausiert"

def test_synthetic_count_requires_valid_selection():
    with TestClient(app) as client:
        assert client.post('/api/count', json={}).status_code == 422
        assert client.post('/api/count', json={'town_ids':['123'],'form_ids':['Verein']}).json()['count'] == 346

def test_results_search_and_limits():
    with TestClient(app) as client:
        first=client.get('/api/researches/sample/results?limit=20')
        assert first.status_code == 200 and len(first.json()['rows']) == 20
        assert first.json()['total'] == 10000
        filtered=client.get('/api/researches/sample/results?q=99999')
        assert filtered.json()['rows'] == []

def test_manual_start_confirmation_and_export():
    with TestClient(app) as client:
        assert client.post('/api/researches',json={}).status_code == 422
        started=client.post('/api/researches',json={'confirmation_id':'one','town_ids':['123'],'form_ids':['Verein']})
        assert started.status_code == 200
        file=client.get('/api/researches/sample/export')
        assert file.status_code == 200
        from openpyxl import load_workbook
        from io import BytesIO
        sheet=load_workbook(BytesIO(file.content)).active
        assert sheet.max_column == 6 and sheet.max_row == 2
        assert sheet.cell(1,1).value == 'Organisation'

def test_pause_resume_and_origin_guard():
    with TestClient(app) as client:
        assert client.post('/api/researches/sample/resume').json()['status'] == 'Läuft'
        assert client.post('/api/researches/sample/resume').status_code == 409
        assert client.post('/api/researches/sample/pause').json()['status'] == 'Pausiert'
        assert client.post('/api/researches/sample/pause',headers={'origin':'http://evil.example'}).status_code == 403
