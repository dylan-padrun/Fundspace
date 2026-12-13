import threading
from fundspace.storage import core
from fundspace.services import sources
from fundspace.services import importer
TOWN={'bfsId':3340,'name':'Rapperswil-Jona','canton':'SG'}
FORM={'uid':'0106','name':{'de':'Aktiengesellschaft'}}
URI='https://register.ld.admin.ch/zefix/company/'
def raw(i):
    return {'ehraid':i,'legalSeatId':3340,'status':'ACTIVE','name':f'Test {i}','legalForm':FORM,'purpose':'Testzweck'}
def test_resume(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    p=core.new_job({'towns':[TOWN],'forms':[FORM],'limit':10})
    monkeypatch.setattr(sources,'candidates',lambda t,c,**kw: [URI+'1',URI+'2'] if not c else [])
    def fail(uri):
        i=uri.rsplit('/',1)[-1]
        if i=='2': raise ConnectionError()
        return raw(int(i))
    monkeypatch.setattr(sources,'public_detail',fail)
    importer.run(p,('x','y'),threading.Event(),0)
    s=core.state(p); assert s['status']=='Unterbrochen' and len(s['records'])==1
    calls=[]
    def detail(uri):
        i=uri.rsplit('/',1)[-1]; calls.append(i); return raw(int(i))
    monkeypatch.setattr(sources,'public_detail',detail)
    importer.run(p,('x','y'),threading.Event(),0)
    assert calls==['2']; s=core.state(p); assert s['status']=='Abgeschlossen' and len(s['records'])==2

def test_pause(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path); p=core.new_job({'towns':[TOWN],'forms':[FORM],'limit':10}); stop=threading.Event(); stop.set()
    def never(*a): raise AssertionError('No request allowed')
    monkeypatch.setattr(sources,'candidates',never); importer.run(p,('x','y'),stop,0); assert core.state(p)['status']=='Pausiert'

def test_identity_and_form():
    import pytest
    with pytest.raises(ValueError): sources.normalize(raw(1),TOWN,URI+'2',{'0106'})
    assert sources.normalize(raw(1),TOWN,URI+'1',{'0151'}) is None
    assert sources.normalize(raw(1),TOWN,URI+'1',{'0106'})['purpose']=='Testzweck'

def test_count_and_cap(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    calls=[]
    def q(text):
        assert 'COUNT(DISTINCT ?company)' in text and '3340' in text and 'https://ld.admin.ch/ech/97/legalforms/0106' in text
        return [{'total':{'value':'3'}}]
    monkeypatch.setattr(sources,'query',q)
    assert sources.count([TOWN],[FORM])==3
    def candidates(t,c,limit,forms):
        assert limit==2 and forms==[FORM]
        return [URI+'1',URI+'2']
    monkeypatch.setattr(sources,'candidates',candidates)
    def detail(uri):
        i=uri.rsplit('/',1)[-1]; calls.append(i); return raw(int(i))
    monkeypatch.setattr(sources,'public_detail',detail)
    p=core.new_job({'towns':[TOWN],'forms':[FORM],'all_forms':False,'limit':2})
    importer.run(p,('x','y'),threading.Event(),0)
    assert calls==['1','2'] and core.state(p)['status']=='Limit erreicht'


def test_redirect_preserves_pending_and_retry_uses_catalog(monkeypatch):
    from types import SimpleNamespace
    from fundspace.services import request_control
    uri = URI + '1'
    p = core.new_job(dict(towns=[TOWN], forms=[FORM], all_forms=True, limit=1))
    monkeypatch.setattr(sources, 'candidates', lambda *a, **kw: [uri])
    monkeypatch.setattr(request_control, 'send', lambda *a, **kw: SimpleNamespace(status_code=302))
    importer.run(p, None, threading.Event())
    s = core.state(p)
    assert s['status'] == 'Unterbrochen'
    assert not s['outcomes'] and not s.get('processed')
    assert s['progress']['3340']['pending'] == [uri]
    calls = []

    def detail(key):
        calls.append(key)
        return dict(raw(1), source='LINDAS', uri=key, legalForm={'uid': FORM['uid']})

    monkeypatch.setattr(sources, 'public_detail', detail)
    for job in (p, core.new_job(core.parameters(p))):
        importer.run(job, None, threading.Event())
        assert core.state(job)['records'][uri]['form'] == FORM['name']['de']
    assert calls == [uri]


def test_worker_reports_storage_failure_even_when_recovery_fails(monkeypatch):
    p = core.new_job(dict(towns=[TOWN], forms=[FORM], limit=1))
    errors = []

    def fail(*args):
        raise core.sqlite3.OperationalError('private detail')

    for name in ('checkpoint', 'state'):
        with monkeypatch.context() as patch:
            patch.setattr(core, name, fail)
            importer.run(p, None, threading.Event(), on_storage_error=lambda: errors.append(p))
    assert errors == [p, p]
    assert core.state(p)['status'] == 'Konfiguriert'
