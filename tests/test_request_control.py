"""All HTTP simulated. No sleep, real register, or credentials."""
from datetime import datetime, timezone
from email.utils import format_datetime
import threading
import pytest
import requests
from fundspace.services import request_control as rc, sources, importer
from fundspace.storage import core

class Clock:
    def __init__(self): self.now=1_800_000_000.0
    def time(self): return self.now
    def sleep(self, seconds): self.now+=seconds

@pytest.fixture
def clock(monkeypatch,tmp_path):
    c=Clock(); monkeypatch.setattr(core,'ROOT',tmp_path)
    monkeypatch.setattr(rc,'time',c)
    def no_network(*a,**kw): pytest.fail('Live network forbidden')
    monkeypatch.setattr(requests,'get',no_network); monkeypatch.setattr(requests,'post',no_network)
    return c

def response(code=200,headers=None,payload=None):
    r=requests.Response(); r.status_code=code; r.headers.update(headers or {}); r.url='https://example.invalid'
    r.json=lambda:payload
    return r

def test_default_and_scoped_configuration(clock):
    # Old global preference is ignored; no new preference file is written.
    core.save(core.ROOT/'request-settings.json',{'mode':'slow','custom_seconds':87})
    assert rc.interval()==10
    for mode,secs in [('normal',5),('gentle',10),('slow',30),('custom',87)]:
        with rc.configured({'mode':mode,'custom_seconds':87}): assert rc.interval()==secs
        assert rc.interval()==10
    assert core.load(core.ROOT/'request-settings.json')['mode']=='slow'

@pytest.mark.parametrize('value',[0,4,121,True,5.0,'10'])
def test_invalid_interval(clock,value):
    with pytest.raises(ValueError): rc.validated({'mode':'custom','custom_seconds':value})
    assert rc.interval()==10

def test_both_register_adapters_share_gap(clock,monkeypatch):
    calls=[]
    def fake_get(*a,**kw):
        calls.append(('get',clock.time())); clock.sleep(2); return response(payload=[])
    def fake_post(*a,**kw):
        calls.append(('post',clock.time())); clock.sleep(3); return response(payload={'results':{'bindings':[]}})
    monkeypatch.setattr(requests,'get',fake_get); monkeypatch.setattr(requests,'post',fake_post)
    t=clock.time(); sources.zefix('/community',('synthetic','synthetic')); sources.query('SELECT * {}'); sources.zefix('/legalForm',None)
    assert calls==[('get',t),('post',t+12),('get',t+25)]
    assert clock.time()==t+27  # no extra wait after last response

def test_setting_change_never_shortens_pending_gap(clock):
    t=clock.time(); rc.send(lambda:response(),30)
    with rc.configured({'mode':'normal','custom_seconds':15}):
        rc.send(lambda:response(),30); assert clock.time()==t+10
    with rc.configured({'mode':'slow','custom_seconds':15}):
        rc.send(lambda:response(),30); assert clock.time()==t+40

@pytest.mark.parametrize('code',[429,503])
@pytest.mark.parametrize('kind',['seconds','date','missing'])
def test_overload_persists_across_actions(clock,code,kind):
    t=clock.time(); header={'Retry-After':'180'} if kind=='seconds' else {'Retry-After':format_datetime(datetime.fromtimestamp(t+180,timezone.utc),usegmt=True)} if kind=='date' else {}
    r=rc.send(lambda:response(code,header),60); assert r.status_code==code
    if kind=='missing':
        assert rc.blocked_until()==0
        rc.send(lambda:response(),30); assert clock.time()==t+10
        return
    deadline=t+180
    assert rc.blocked_until()==deadline
    # New calls reread persisted state, as after app restart; settings cannot override.
    with rc.configured({'mode':'normal','custom_seconds':15}), pytest.raises(rc.Cooldown):
        rc.send(lambda:pytest.fail('blocked'),30)
    clock.now=deadline; rc.send(lambda:response(),30)
    assert rc.blocked_until()==0

def test_transient_backoff_and_bounded_retries(clock):
    t=clock.time(); calls=[]
    def failed(): calls.append(clock.time()); raise requests.Timeout()
    with pytest.raises(requests.Timeout): rc.send(failed,30)
    assert calls==[t,t+15,t+45]
    assert rc.blocked_until()==0
    rc.send(lambda:response(),30); assert clock.time()==t+55

def test_auth_error_not_retried(clock):
    calls=[]; r=rc.send(lambda:calls.append(1) or response(401),30)
    assert r.status_code==401 and calls==[1]

def test_cancel_before_or_during_wait(clock):
    rc.send(lambda:response(),30)
    class Stop:
        def is_set(self): return False
        def wait(self,seconds): return True
    with rc.cancellable(Stop()), pytest.raises(rc.Paused): rc.send(lambda:pytest.fail('cancelled'),30)
    stop=threading.Event(); stop.set()
    with rc.cancellable(stop), pytest.raises(rc.Paused): rc.send(lambda:pytest.fail('cancelled'),30)

def test_cancel_after_response_preserves_cooldown(clock):
    stop=threading.Event()
    def call(): stop.set(); return response()
    with rc.cancellable(stop): assert rc.send(call,30).status_code==200
    assert core.load(core.ROOT/'request-protection.json')['next_at']==clock.time()+10

def test_parallel_rejected(clock):
    def call():
        with pytest.raises(rc.Busy): rc.send(lambda:pytest.fail('parallel'),30)
        return response()
    rc.send(call,30)
    with rc._process_lock(), pytest.raises(rc.Busy): rc.send(lambda:pytest.fail('parallel process'),30)

def test_corrupt_state_fails_closed(clock):
    core.save(core.ROOT/'request-protection.json',{'next_at':'bad'})
    with pytest.raises(ValueError): rc.send(lambda:pytest.fail('unsafe'),30)

def test_preflight_reservation_survives_crash(clock):
    t=clock.time()
    def crash(): raise KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt): rc.send(crash,30)
    assert core.load(core.ROOT/'request-protection.json')['next_at']==t+70
    rc.send(lambda:response(),30); assert clock.time()==t+70

def test_import_pause_during_wait_no_cursor_advance(clock,monkeypatch):
    t={'bfsId':3340,'name':'Test','canton':'SG'}; f={'uid':'0106','name':{'de':'AG'}}
    p=core.new_job({'towns':[t],'forms':[f],'limit':1})
    uri=sources.COMPANY+'1'
    monkeypatch.setattr(sources,'candidates',lambda *a,**kw:[uri])
    def detail(*a): raise rc.Paused()
    monkeypatch.setattr(sources,'public_detail',detail)
    importer.run(p,None,threading.Event()); s=core.state(p)
    assert s['status']=='Pausiert' and s['progress']['3340']['pending']==[uri] and not s['records']

def test_legacy_job_deadline_inherited(clock):
    deadline=clock.time()+120
    p=core.new_job({'manual':True})
    s=core.state(p); s['retry_until']=datetime.fromtimestamp(deadline,timezone.utc).isoformat(); core.save(p/'state.json',s)
    assert rc.blocked_until()==deadline
    with pytest.raises(rc.Cooldown): rc.send(lambda:pytest.fail('blocked legacy'),30)
    clock.now=deadline; rc.send(lambda:response(),30); assert rc.blocked_until()==0


def test_retry_after_other_5xx_no_early_retry(clock):
    t=clock.time(); calls=[]
    r=rc.send(lambda:calls.append(1) or response(502,{'Retry-After':'45'}),30)
    assert r.status_code==502 and calls==[1] and rc.blocked_until()==t+45

@pytest.mark.parametrize('value',[None, [], 'broken'])
def test_existing_invalid_protection_file_never_bypasses_gate(clock,value):
    core.save(core.ROOT/'request-protection.json',value)
    with pytest.raises(ValueError):
        rc.send(lambda:pytest.fail('unsafe'),30)
    assert core.load(core.ROOT/'request-protection.json')==value


def test_job_config_is_scoped_and_used_by_importer(clock,monkeypatch):
    town={'bfsId':3340,'name':'Test','canton':'SG'}
    form={'uid':'0106','name':{'de':'AG'}}
    config={'mode':'custom','custom_seconds':23}
    p=core.new_job({'towns':[town],'forms':[form],'limit':1,'request_config':config})
    calls=[]
    def candidates(*a,**kw):
        calls.append(rc.interval(rc.CONFIG.get()))
        return []
    monkeypatch.setattr(sources,'candidates',candidates)
    importer.run(p,None,threading.Event())
    assert calls==[23] and rc.CONFIG.get() is None

def test_explicit_short_server_retry_not_extended(clock):
    t=clock.time()
    rc.send(lambda:response(429,{'Retry-After':'12'}),30)
    assert rc.blocked_until()==t+12
    clock.now=t+12
    rc.send(lambda:response(),30)
    assert clock.time()==t+12
