import threading
from datetime import datetime, timezone, timedelta
import pytest
import requests
from fundspace.storage import core, register_cache
from fundspace.services import sources, importer
from fundspace.ui.ui_sidebar import status_markup

TOWN={'bfsId':3340,'name':'Rapperswil-Jona','canton':'SG'}
OTHER={'bfsId':3342,'name':'Eschenbach (SG)','canton':'SG'}
FORM={'uid':'0106','name':{'de':'Aktiengesellschaft'}}
U=sources.COMPANY

def public(i,seat=3340,form='0106'):
    return {'ehraid':str(i),'legalSeatId':seat,'legalForm':{'uid':form},'name':'Synthetisch '+str(i),'purpose':'','uid':'','status':'ACTIVE','source':'LINDAS','uri':U+str(i)}

@pytest.fixture
def local(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    monkeypatch.setattr(sources,'detail',lambda *a: pytest.fail('REST detail forbidden for regional import'))
    return tmp_path

def job(towns=None,limit=8):
    return core.new_job({'towns':towns or [TOWN],'forms':[FORM],'limit':limit,'all_forms':False})

def run(p): importer.run(p,None,threading.Event(),0)

def test_official_code_filter():
    q=sources.pattern([TOWN,OTHER],[FORM]); assert '<'+sources.LEGAL_FORM+'0106>' in q
    assert '3340' in q and '3342' in q and 'Aktiengesellschaft' not in q
    assert sources.GRAPH in q
    with pytest.raises(ValueError): sources.pattern([TOWN],[{'uid':'"}'}])

def test_public_rdf_mapping(monkeypatch):
    def binding(v): return {'value':v}
    monkeypatch.setattr(sources,'query',lambda q:[{k:binding(v) for k,v in {'company':U+'1','municipality':sources.MUNICIPALITY+'3340','type':sources.LEGAL_FORM+'0106','legalName':'Synthetisch','uid':'CHE000000001'}.items()}])
    raw=sources.public_detail(U+'1'); assert raw['legalSeatId']==3340 and raw['purpose']=='' and raw['uid']=='CHE000000001'
    assert sources.normalize(raw,TOWN,U+'1',{'0106':FORM})['form']=='Aktiengesellschaft'

def test_cross_job_cache_and_no_notes(local,monkeypatch):
    monkeypatch.setattr(sources,'candidates',lambda t,c,**kw:[U+'1'] if not c else [])
    calls=[]
    monkeypatch.setattr(sources,'public_detail',lambda uri:(calls.append(uri),public(1))[1])
    p=job(); run(p); s=core.state(p); assert s['status']=='Abgeschlossen'
    s['records'][U+'1']['notes']=['private synthetic note']; core.persist(p,s)
    q=job(); run(q); s2=core.state(q)
    assert calls==[U+'1'] and s2['counters']=={'reused':1}
    assert 'notes' not in s2['records'][U+'1'] and s2['records'][U+'1']['date']==s['records'][U+'1']['date']

def test_cache_expired(local):
    register_cache.put(U+'1',public(1),(datetime.now(timezone.utc)-timedelta(hours=25)).isoformat())
    assert register_cache.get(U+'1') is None

def test_duplicate_and_moved_record(local,monkeypatch):
    monkeypatch.setattr(sources,'candidates',lambda t,c,**kw:[U+'1',U+'2',U+'3'] if not c else [])
    monkeypatch.setattr(sources,'public_detail',lambda uri: public(1,9999) if uri==U+'1' else None if uri==U+'2' else public(3))
    p=job([TOWN,OTHER]); run(p); s=core.state(p)
    assert s['processed']==3 and list(s['records'])==[U+'3']
    assert s['counters']=={'not_matching':1,'missing':1,'downloaded':1}

def test_identity_stop(local,monkeypatch):
    monkeypatch.setattr(sources,'candidates',lambda t,c,**kw:[U+'1'])
    monkeypatch.setattr(sources,'public_detail',lambda uri:public(2))
    p=job(); run(p); s=core.state(p)
    assert s['status']=='Unterbrochen' and not s['records'] and not s.get('processed',0)

def test_journal_replays_without_checkpoint(local):
    p=job(); s=core.state(p); core.begin_journal(p,s)
    s['progress']={'3340':{'cursor':'','done':False,'pending':[U+'1',U+'2']}}; core.checkpoint(p,s)
    core.commit_result(p,s,'3340',U+'1',{'name':'Synthetisch'},'downloaded')
    # Simulates crash after fsync but before checkpoint.
    r=core.state(p); assert r['processed']==1 and r['progress']['3340']['pending']==[U+'2']
    assert r['records'][U+'1']['name']=='Synthetisch' and U+'1' in r['outcomes']
    assert 'records' not in core.load(p/'state.json')

def test_partial_tail_preserved(local):
    p=job(); s=core.state(p); core.begin_journal(p,s)
    core.commit_result(p,s,'3340',U+'1',{'name':'Synthetisch'},'downloaded')
    with (p/'records.jsonl').open('ab') as f: f.write(b'{broken')
    r=core.state(p); assert r['journal_warning'] and r['processed']==1
    core.begin_journal(p,r)
    assert list(p.glob('journal-tail-*.bak')) and not core.state(p).get('journal_warning')
    core.commit_result(p,r,'3340',U+'2',{'name':'Synthetisch 2'},'downloaded')
    assert core.state(p)['processed']==2

def test_legacy_records_preserved(local):
    p=job(); core.manual(p,'Alt','Verein','Jona','','synthetisch'); s=core.state(p)
    core.begin_journal(p,s); assert core.state(p)['records']==s['records']
    core.manual(p,'Neu','Verein','Jona','','synthetisch'); assert len(core.state(p)['records'])==2

def test_retry_after_no_requests(local,monkeypatch):
    response=requests.Response(); response.status_code=429; response.headers['Retry-After']='120'
    def busy(*a,**kw): raise requests.HTTPError(response=response)
    monkeypatch.setattr(sources,'candidates',busy); p=job(); run(p)
    assert core.state(p)['status']=='Pausiert' and core.state(p)['retry_until']
    monkeypatch.setattr(sources,'candidates',lambda *a,**kw:pytest.fail('retry blocked'))
    run(p); assert core.state(p)['status']=='Pausiert'

def test_catalog_validation(monkeypatch):
    monkeypatch.setattr(sources,'zefix',lambda path,auth: [TOWN,OTHER] if path=='/community' else [FORM])
    assert sources.catalogs(None)==([TOWN,OTHER],[FORM])
    monkeypatch.setattr(sources,'zefix',lambda path,auth: [TOWN,TOWN] if path=='/community' else [FORM])
    with pytest.raises(ValueError): sources.catalogs(None)

def test_sidebar_check_time():
    assert 'Letzte Prüfung: erfolgreich' in status_markup(True,{'ok':True,'date':'2026-11-28T20:00:00+00:00'})
    assert 'fehlgeschlagen' in status_markup(True,{'ok':False,'date':'2026-11-28T20:00:00+00:00'})

def test_corrupt_checkpoint_fails_closed(local):
    p=job(); (p/'state.json').write_text('{broken',encoding='utf8')
    with pytest.raises(ValueError): core.state(p)
    with pytest.raises(ValueError): run(p)
    assert (p/'state.json').read_text()=='{broken'


def test_move_within_selected_area(local,monkeypatch):
    monkeypatch.setattr(sources,'candidates',lambda t,c,**kw:[U+'1'] if not c else [])
    monkeypatch.setattr(sources,'public_detail',lambda uri:public(1,3342))
    p=job([TOWN,OTHER]); run(p); s=core.state(p)
    assert s['processed']==1 and s['records'][U+'1']['town']=='Eschenbach (SG)'
