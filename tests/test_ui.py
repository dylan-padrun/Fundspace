"""Streamlit AppTest integration; no real network, credentials or personal files."""
from pathlib import Path
import pytest
pytest.importorskip('streamlit')
from streamlit.testing.v1 import AppTest
from fundspace.storage import core
from fundspace.services import sources

APP = Path(__file__).resolve().parents[1] / 'src/fundspace/app.py'

@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setattr('fundspace.platform_support.require_windows', lambda: None)
    monkeypatch.setattr(core,'ROOT',tmp_path)
    core.save(tmp_path/'catalogs.json',{'towns':[{'bfsId':3340,'name':'Rapperswil-Jona','canton':'SG'}], 'forms':[{'uid':'1','name':{'de':'Stiftung'}}]})
    core.save(tmp_path/'settings.json',{'user':'synthetic'})
    monkeypatch.setattr(sources,'count',lambda *a:5)
    from fundspace.services import ai
    monkeypatch.setattr(ai,'available_models',lambda: [{'name':ai.MODEL,'digest':'test'}])
    return AppTest.from_file(APP, default_timeout=15)

def test_wizard_back_and_confirmation(app):
    app.run(); assert not app.exception
    app.multiselect[0].set_value(['3340']).run()
    app.button(key='next1').click().run()
    app.button(key='back2').click().run()
    assert app.multiselect[0].value==['3340']
    app.button(key='next1').click().run(); next(b for b in app.button if b.label=='Alle auswählen').click().run(); app.button(key='next2').click().run()
    next(b for b in app.button if b.label=='Trefferzahl ermitteln').click().run()
    app.button(key='next3').click().run(); app.button(key='next4').click().run()
    assert any('Bereit für deine Recherche?' in m.value for m in app.markdown)
    assert not app.exception

def test_single_export_and_separate_analysis(app,monkeypatch):
    p=core.new_job({'manual':True}); core.manual(p,'Test','Verein','Jona','Kultur','Quelle')
    original=core.export; calls=[]
    def export(*a,**kw): calls.append(1); return original(*a,**kw)
    monkeypatch.setattr(core,'export',export)
    app.run(); next(b for b in app.button if b.label=='Meine Recherchen').click().run()
    assert not app.exception and not calls
    app.button(key='open_research_'+p.name).click().run()
    assert not app.exception and len(calls)==1
    assert len(app.get('download_button'))==1
    assert not any(b.label in ('Excel erstellen','Mit KI bewerten') for b in app.button)
    app.run(); assert len(calls)==1
    next(b for b in app.button if b.label=='KI-Bewertungen').click().run()
    assert not app.exception and any('Vereinsprofile' in i.value for i in app.info)


def test_analysis_page_manual_start_and_repeat(app, monkeypatch):
    from fundspace.services import ai
    p = core.new_job({'manual': True})
    core.manual(p, 'Test', 'Verein', 'Jona', 'Kultur', 'Quelle')
    core.save(core.ROOT/'profiles.json', {'p': {'id':'p','name':'Verein','version':'v1','text':'Kultur'}})
    calls = []
    monkeypatch.setattr(ai, 'model_info', lambda: calls.append('model') or {})
    monkeypatch.setattr(ai, 'run_batch', lambda *args: calls.append('batch') or 0)
    app.run()
    app.button(key='fs_nav_KI-Bewertungen').click().run()
    assert not app.get('download_button')
    app.selectbox(key='analysis_choose_job').set_value(str(p)).run()
    assert not app.get('download_button')
    app.selectbox(key='analysis_choose_profile').set_value('p').run()
    assert not calls and len(app.get('download_button')) == 1
    app.button(key='analysis_start').click().run()
    assert calls == ['model', 'batch'] and not app.exception
    assert len(app.get('download_button')) == 1
    app.run()
    assert calls == ['model', 'batch']
    app.button(key='fs_nav_Vereinsprofile').click().run()
    app.button(key='fs_nav_KI-Bewertungen').click().run()
    assert calls == ['model', 'batch']
    assert app.selectbox(key='analysis_choose_job').value == str(p)
    assert app.selectbox(key='analysis_choose_profile').value == 'p'
    app.button(key='analysis_start').click().run()
    assert calls == ['model', 'batch', 'model', 'batch'] and not app.exception


def test_count_gate_and_transparency(app):
    app.run(); app.multiselect[0].set_value(['3340']).run()
    app.button(key='next1').click().run(); next(b for b in app.button if b.label=='Alle auswählen').click().run(); app.button(key='next2').click().run()
    assert app.button(key='next3').disabled
    assert not any(r.label=='Downloadumfang' for r in app.radio)
    assert not any('Was ist Zefix?' in m.value for m in app.markdown)
    assert not any('Was ist LINDAS?' in m.value for m in app.markdown)
    next(b for b in app.button if b.label=='Trefferzahl ermitteln').click().run()
    assert not app.button(key='next3').disabled
    assert app.metric[0].value=='5'
    assert not any(r.label=='Downloadumfang' for r in app.radio)
    app.button(key='next3').click().run()
    assert any(r.label=='Downloadumfang' for r in app.radio)
    assert not any('Was ist Zefix?' in m.value for m in app.markdown)
    assert not any('Verfügbare Organisationen ermitteln' in m.value for m in app.markdown)
    assert any('fundspace-panel-title active' in m.value and 'Downloadumfang' in m.value for m in app.markdown)
    app.button(key='step1').click().run()
    app.multiselect[0].set_value([]).run()
    assert app.button(key='next1').disabled
    assert 'preview' not in app.session_state


def test_all_main_pages_render_with_workspace(app):
    app.run()
    assert not app.exception
    for label in ('Meine Recherchen','KI-Bewertungen','Vereinsprofile','Einstellungen','Neue Recherche'):
        if label in ('Meine Recherchen','Neue Recherche') and not any(b.label==label for b in app.button):
            app.button(key='fs_nav_Recherche').click().run()
        next(b for b in app.button if b.label==label).click().run()
        assert not app.exception
        assert any('st-key-fs_shell' in m.value for m in app.markdown)


def test_top_navigation_and_selection(app):
    app.run()
    assert not app.exception
    assert not app.sidebar.button
    assert all(any(b.label==label for b in app.button) for label in ('Recherche','KI-Bewertungen','Vereinsprofile','Einstellungen','Neue Recherche','Meine Recherchen'))
    assert any('SYSTEMSTATUS' in m.value and 'Verbindung nicht aktuell geprüft' in m.value for m in app.markdown)
    app.button(key='fs_subnav_Meine Recherchen').click().run()
    app.button(key='fs_nav_Einstellungen').click().run()
    assert app.session_state['page']=='Einstellungen' and not app.exception
    app.button(key='fs_nav_Recherche').click().run()
    assert app.session_state['page']=='Meine Recherchen' and not app.exception
    app.button(key='fs_subnav_Neue Recherche').click().run()
    assert app.session_state['page']=='Neue Recherche' and not app.exception


def test_request_speed_in_wizard_not_settings(app):
    app.run(); next(b for b in app.button if b.label=='Einstellungen').click().run()
    assert not app.exception and not any(r.label=='Abrufgeschwindigkeit' for r in app.radio)
    app.button(key='fs_nav_Recherche').click().run()
    app.multiselect[0].set_value(['3340']).run()
    app.button(key='next1').click().run()
    next(b for b in app.button if b.label=='Alle auswählen').click().run()
    app.button(key='next2').click().run()
    next(r for r in app.radio if r.label=='Abrufgeschwindigkeit').set_value('Besonders schonend · 30 Sekunden').run()
    assert app.session_state['wizard_request_config']['mode']=='slow' and not app.exception


def test_local_model_settings(app,monkeypatch):
    from fundspace.services import ai
    models=[{'name':'qwen3:8b','digest':'a'},{'name':'gemma3:12b','digest':'b'}]
    monkeypatch.setattr(ai,'available_models',lambda: models)
    def save(name):
        info=next(m for m in models if m['name']==name)
        core.save(core.ROOT/'ai-model.json',info); return info
    monkeypatch.setattr(ai,'save_model',save)
    app.run(); app.button(key='fs_nav_Einstellungen').click().run()
    assert not app.exception and app.radio(key='ai_choose_model').value=='qwen3:8b'
    app.radio(key='ai_choose_model').set_value('gemma3:12b').run()
    app.button(key='ai_save').click().run()
    assert core.selected_model()==models[1] and not app.exception
    app.button(key='ai_refresh').click().run()
    assert app.radio(key='ai_choose_model').value=='gemma3:12b'


def test_first_real_batch_keeps_receipt_and_invalidates_on_external_switch(app, monkeypatch):
    from test_ai_quality import mock_generate, INFO
    from fundspace.storage.sqlite_store import SQLiteStore
    checks = []
    original = SQLiteStore.integrity_check

    def count_checks(db):
        checks.append(1)
        return original(db)

    monkeypatch.setattr(SQLiteStore, 'integrity_check', count_checks)
    calls = mock_generate(monkeypatch)
    p = core.new_job({'manual': True})
    core.manual(p, 'Test', 'Verein', 'Ort', 'Kultur', 'Quelle')
    core.save(core.ROOT/'profiles.json', {'p': dict(id='p', name='Test', version='v', text='Kultur')})
    assert core.selected_model()['digest'] is None
    app.run()
    next(b for b in app.button if b.label == 'KI-Bewertungen').click().run()
    app.selectbox(key='analysis_choose_job').set_value(str(p)).run()
    app.selectbox(key='analysis_choose_profile').set_value('p').run()
    app.button(key='analysis_start').click().run()
    assert not app.exception
    assert core.selected_model() == INFO
    assert app.session_state['fs_analysis_page_run']['status'] == 'finished'
    assert app.button(key='analysis_start').disabled
    assert len(checks) == 1
    # A separate session confirms a replacement under the same model name.
    from fundspace.services import ai
    replacement = dict(INFO, digest='other')
    monkeypatch.setattr(ai, 'available_models', lambda: [replacement])
    monkeypatch.setattr(ai, '_tags', lambda: [dict(replacement, size=100)])
    other = AppTest.from_file(APP, default_timeout=15)
    other.run()
    other.button(key='fs_nav_Einstellungen').click().run()
    other.button(key='ai_save').click().run()
    assert not other.exception and core.selected_model() == replacement
    assert len(checks) == 2
    app.run()
    assert app.button(key='analysis_start').disabled
    assert 'fs_analysis_page_run' not in app.session_state
    assert len(calls) == 1


def test_openai_uses_pdf_text_and_requires_manual_start(app, monkeypatch):
    from fundspace import platform_support
    from fundspace.services import openai_api

    calls = []
    monkeypatch.setattr(platform_support, 'openai_key', lambda: 'sk-synthetic')

    def generate(payload, *args):
        calls.append(payload)
        return {'status': 'suitable', 'reason': 'Kultur passt.', 'research_needed': None}

    monkeypatch.setattr(openai_api, 'generate', generate)
    p = core.new_job({'manual': True})
    core.manual(p, 'Test', 'Verein', 'Ort', 'Kultur', 'Quelle')
    profile = dict(id='p', name='Testverein', version='v1', text='Kulturauftrag aus dem Vereins-PDF')
    core.save(core.ROOT/'profiles.json', {'p': profile})
    core.save_ai_provider('openai')
    app.run()
    next(b for b in app.button if b.label == 'KI-Bewertungen').click().run()
    app.selectbox(key='analysis_choose_job').set_value(str(p)).run()
    app.selectbox(key='analysis_choose_profile').set_value('p').run()
    assert not app.button(key='analysis_start').disabled
    assert any('Modelltraining verwendet werden.' in item.value for item in app.warning)
    assert not app.exception
    assert not calls
    app.button(key='analysis_start').click().run()
    assert len(calls) == 1 and not app.exception
    assert 'Kulturauftrag aus dem Vereins-PDF' in calls[0]
    app.run()
    assert len(calls) == 1


def test_openai_key_status_and_session_check_are_separate(app, monkeypatch):
    from fundspace import platform_support
    from fundspace.services import openai_api

    stored = {'key': True}
    calls = []
    core.save_ai_provider('openai')
    monkeypatch.setattr(platform_support, 'openai_key_saved', lambda: stored['key'])
    monkeypatch.setattr(platform_support, 'remove_openai_key', lambda: stored.update(key=False))
    monkeypatch.setattr(openai_api, 'check_connection', lambda: calls.append('checked'))

    def button(label):
        return next(item for item in app.button if item.label == label)

    def captions():
        return {item.value for item in app.caption}

    app.run()
    button('Einstellungen').click().run()
    assert 'API-Schlüssel gespeichert.' in captions()
    assert 'Modellzugriff in dieser Sitzung noch nicht geprüft.' in captions()
    assert not calls
    button('Modellzugriff prüfen').click().run()
    app.run()
    assert calls == ['checked']
    assert any('Letzte Prüfung in dieser Sitzung' in item.value for item in app.success)
    button('Schlüssel entfernen').click().run()
    assert 'Kein API-Schlüssel gespeichert.' in captions()
    assert 'Modellzugriff in dieser Sitzung noch nicht geprüft.' in captions()
    assert button('Modellzugriff prüfen').disabled
