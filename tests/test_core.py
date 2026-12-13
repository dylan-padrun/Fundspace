import io
from fundspace.storage import core
from openpyxl import load_workbook

def test_export(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    p=core.new_job({'manual':True}); core.manual(p,'=1+1','Verein','Jona','Kultur','Quelle')
    w=load_workbook(io.BytesIO(core.export(p))); s=w['Ergebnisse']; assert s.max_column==6; assert s['A2'].data_type=='s'; assert s['E2'].value=='Nicht bewertet'; assert len(core.state(p)['records'])==1

def test_profile(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path); p=core.new_job({}); core.manual(p,'A','AG','Ort','Zweck','Quelle'); s=core.state(p); r=next(iter(s['records'].values())); a={'id':'a','version':'1'}; r['assessments']={'a':{'status':'Geeignet','reason':'Test','rules':core.RULE_VERSION,'version':'1','basis':core.basis(r)}}; assert core.rows(s,a)[0][4]=='Geeignet'; assert core.rows(s,{'id':'b','version':'1'})[0][4]=='Nicht bewertet'; assert core.rows(s,{'id':'a','version':'2'})[0][4]=='Bewertung veraltet'


def test_export_invalid_xml_text_preserves_original(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    p=core.new_job({'manual':True})
    original='Kultur\x00\x0b\ufffe und Bildung\nFilm\tKind'
    core.manual(p,'=1+1','Verein','Jona',original,'Test')
    w=load_workbook(io.BytesIO(core.export(p)))
    assert w['Ergebnisse']['D2'].value=='Kultur\ufffd\ufffd\ufffd und Bildung\nFilm\tKind'
    assert w['Ergebnisse']['A2'].data_type=='s'
    assert next(iter(core.state(p)['records'].values()))['purpose']==original
