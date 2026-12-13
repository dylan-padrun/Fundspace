"""SQLite foundation tests: no real application data, HTTP or model calls."""
from copy import deepcopy
import sqlite3

import pytest

from fundspace.storage import core
from fundspace.storage.sqlite_store import SQLiteStore, StorageError, SCHEMA_VERSION


@pytest.fixture
def store(tmp_path):
    db = SQLiteStore(tmp_path / 'isolated' / 'fundspace.db')
    db.initialize()
    return db


def sample():
    record = {'name':'Musterverein', 'form':'Verein', 'town':'Testgemeinde',
              'purpose':'Film und Bildung', 'raw':{'uid':'synthetisch'},
              'notes':[{'text':'Lokale Notiz'}]}
    old = {'version':'old', 'status':'Geeignet', 'reason':'Beispiel.', 'model':'qwen3:8b', 'model_digest':'old-digest'}
    record['assessment_history'] = {'p':[old,dict(old,version='older')], 'empty':[]}
    record['assessments'] = {'p':dict(old,version='new',model_digest='new-digest')}
    record['assessment_failures'] = {'other':{'version':'v1','reason':'Testfehler'}}
    return {'status':'Pausiert','records':{'register:1':record,'manual:abc':{'name':'Manueller Eintrag','assessments':{}}},
            'outcomes':{'register:1':'downloaded','register:2':'missing'},
            'progress':{'3340':{'cursor':'register:2','pending':['register:3'],'done':False}},
            'processed':2,'counters':{'downloaded':1,'missing':1},'_seq':3,
            'retry_until':'2026-12-05T13:10:00+00:00'}


def test_construction_and_missing_database_do_not_create_file(tmp_path):
    path = tmp_path / 'absent' / 'fundspace.db'
    store = SQLiteStore(path)
    with pytest.raises(sqlite3.OperationalError):
        store.research_ids()
    assert not path.parent.exists()


def test_initialize_twice_and_integrity(store):
    store.initialize()
    with store.transaction() as conn:
        assert conn.execute('PRAGMA user_version').fetchone()[0] == SCHEMA_VERSION
        assert conn.execute('PRAGMA foreign_keys').fetchone()[0] == 1
    assert store.integrity_check() == (['ok'],[])


def test_refuse_unrelated_database(tmp_path):
    path = tmp_path / 'other.db'
    with sqlite3.connect(path) as conn:
        conn.execute('CREATE TABLE unrelated (value TEXT)')
    with pytest.raises(StorageError):
        SQLiteStore(path).initialize()
    with sqlite3.connect(path) as conn:
        assert conn.execute('SELECT name FROM sqlite_master WHERE type=\'table\'').fetchall() == [('unrelated',)]


def test_refuse_newer_schema(store):
    with sqlite3.connect(store.path) as conn:
        conn.execute('PRAGMA user_version = 999')
    with pytest.raises(StorageError):
        store.initialize()
    with pytest.raises(StorageError):
        store.research_ids()


def test_research_roundtrip_including_history_and_failed_outcomes(store):
    state = sample()
    params = {'limit':100, 'request_config':{'mode':'gentle','custom_seconds':15}}
    assert store.create_research('r1',params,state)==0
    result = SQLiteStore(store.path).read_research('r1')
    assert result==(params,state,0)
    assert list(result[1]['records'])==list(state['records'])
    assert list(result[1]['outcomes'])==list(state['outcomes'])
    assert store.integrity_check()==(['ok'],[])
    assert store.profile_versions('p')=={'old':None,'older':None,'new':None}
    assert store.profiles()=={}  # historic references must not become selectable profiles
    assert core.basis(result[1]['records']['register:1'])==core.basis(state['records']['register:1'])


def test_duplicate_research_id_cannot_replace_data(store):
    state = sample()
    store.create_research('r',{},state)
    with pytest.raises(sqlite3.IntegrityError):
        store.create_research('r',{},dict(state,status='Läuft'))
    assert store.read_research('r')==({},state,0)


def test_researches_share_identity_but_not_evidence_or_assessments(store):
    a=sample(); b=deepcopy(a)
    b['records']['register:1']['purpose']='Neuer Zweck'
    b['records']['register:1'].pop('assessments')
    store.create_research('a',{},a); store.create_research('b',{},b)
    assert store.read_research('a')[1]==a
    assert store.read_research('b')[1]==b
    with store.transaction() as conn:
        assert conn.execute('SELECT COUNT(*) FROM organizations WHERE record_key=?',('register:1',)).fetchone()[0]==1
        assert conn.execute('SELECT COUNT(*) FROM research_results WHERE record_key=?',('register:1',)).fetchone()[0]==2


def test_stale_writer_rejected(store):
    state=sample(); store.create_research('r',{},state)
    next_state=dict(state,status='Abgeschlossen')
    assert store.replace_research('r',next_state,expected_revision=0)==1
    with pytest.raises(StorageError):
        store.replace_research('r',state,expected_revision=0)
    assert store.read_research('r')==({},next_state,1)


def test_failed_snapshot_write_rolls_back_data_and_revision(store):
    state=sample(); store.create_research('r',{},state)
    bad=deepcopy(state); bad['records']['manual:abc']['assessments']={'p':'invalid'}
    with pytest.raises(StorageError):
        store.replace_research('r',bad,expected_revision=0)
    assert store.read_research('r')==({},state,0)
    assert store.integrity_check()==(['ok'],[])


def test_failed_create_rolls_back_all_related_tables(store):
    bad=sample(); bad['records']['manual:abc']='invalid'
    with pytest.raises(StorageError):
        store.create_research('r',{},bad)
    assert store.research_ids()==[]
    with store.transaction() as conn:
        for name in ('organizations','research_results','assessments','club_profiles','club_profile_versions','ai_models'):
            assert conn.execute(f'SELECT COUNT(*) FROM {name}').fetchone()[0]==0


def test_foreign_keys_prevent_orphaned_assessment(store):
    with pytest.raises(sqlite3.IntegrityError):
        with store.transaction(write=True) as conn:
            conn.execute('INSERT INTO assessments VALUES (?,?,?,?,?,?,?,?)',('absent','key','p',None,'current',0,None,'{}'))
    assert store.integrity_check()==(['ok'],[])


def test_profiles_and_model_versions(store):
    store.create_research('r',{},sample())
    p={'id':'p','name':'Testverein','version':'old','text':'Alter Text'}
    q=dict(p,version='new',text='Neuer Text')
    store.save_profile(p); store.save_profile(q)
    assert store.profiles()=={'p':q}
    assert store.profile_versions('p')=={'old':p,'new':q,'older':None}
    store.save_setting('ai-model',{'name':'qwen3:8b','digest':'new-digest'})
    store.save_setting('ai-model',{'name':'qwen3:8b','digest':None})
    store.save_setting('ai-model',{'name':'qwen3:8b','digest':None})
    with store.transaction() as conn:
        assert conn.execute('SELECT COUNT(*) FROM ai_models').fetchone()[0]==3


def test_settings_do_not_accept_password_fields(store):
    store.save_setting('user','synthetic-user')
    with pytest.raises(StorageError):
        store.save_setting('user',{'user':'synthetic','password':'not-allowed'})
    with pytest.raises(StorageError):
        store.save_setting('ai-model',{'name':'qwen3:8b','password':'not-allowed'})
    assert store.setting('user')=='synthetic-user'
    assert store.setting('missing','fallback')=='fallback'


def test_cache_and_request_state_preserve_separation(store):
    raw={'source':'LINDAS','uri':'register:1','name':'Test','notes':['private'],'assessments':{'p':'private'}}
    store.save_cache('register:1',raw,'2026-12-05T12:00:00+00:00')
    assert store.cached('register:1')==({'source':'LINDAS','uri':'register:1','name':'Test'},'2026-12-05T12:00:00+00:00')
    with pytest.raises(StorageError):
        store.save_cache('register:2',raw,'2026-12-05T12:00:00+00:00')
    value={'last_end':100,'next_at':110,'blocked_until':120}
    store.save_request_state(value)
    with pytest.raises(StorageError):
        store.save_request_state({'blocked_until':-1})
    assert SQLiteStore(store.path).request_state()==value


def test_active_legacy_store_unaffected(tmp_path, monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path/'legacy')
    job=core.new_job({'manual':True})
    core.manual(job,'Testverein','Verein','Testgemeinde','Film','Test')
    snapshot=core.state(job)
    before={p.relative_to(core.ROOT):p.read_bytes() for p in core.ROOT.rglob('*') if p.is_file()}
    isolated=SQLiteStore(tmp_path/'test.db'); isolated.initialize()
    isolated.create_research('r',{},snapshot)
    assert isolated.read_research('r')[1]==snapshot
    assert before=={p.relative_to(core.ROOT):p.read_bytes() for p in core.ROOT.rglob('*') if p.is_file()}
    assert not (core.ROOT/'fundspace.db').exists()
