import io
from fundspace.storage import core
from fundspace.services.views import research as research_view
from fundspace.services.user_messages import explain
from openpyxl import load_workbook

def test_labels_no_internal_ids():
    assert research_view.label({'towns':[{'name':'Bubikon'}]}, {'records':{'1':{}}}, '2026-11-28T12:00:00+00:00').startswith('Bubikon · 28.11.2026')
    assert '1 Organisationen' in research_view.label({}, {'records':{'1':{}}}, '2026-11-28T12:00:00+00:00')

def test_scope_profile_specific():
    s={'records':{'a':{'assessments':{'p':{'status':'Nicht geeignet'}}},'b':{'assessments':{'q':{'status':'Bewertet'}}},'c':{}}}
    assert research_view.assessment_keys(s,{'id':'p'},True)==['b','c']
    assert research_view.assessment_keys(s,{'id':'p'},False)==['a','b','c']

def test_export_hidden_metadata_visible_partial(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    p=core.new_job({'limit':5,'estimated_total':20}); core.manual(p,'A','AG','Jona','Kultur','Quelle')
    snap=core.state(p); core.manual(p,'B','AG','Jona','Kultur','Quelle')
    w=load_workbook(io.BytesIO(core.export(p,snapshot=snap)))
    assert w['Ergebnisse'].max_row==2 and w['Ergebnisse'].max_column==6
    assert w['Metadaten'].sheet_state=='hidden' and w['Registerdaten'].sheet_state=='hidden'
    assert w['Informationen'].sheet_state=='visible' and w['Informationen']['B3'].value=='Ja'

def test_errors_do_not_echo_private_details():
    e=ValueError('private password example')
    for action in ['count','profile','assessment','connection','export','start']:
        assert 'private password' not in explain(e,action)

def test_interrupted_status():
    assert research_view.effective_status({'status':'Läuft'},False)=='Unterbrochen'
    assert research_view.effective_status({'status':'Limit erreicht'},False)=='Downloadlimit erreicht'
