"""Offline database QA; synthetic data only, no application changes."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import time

import pytest
from fundspace.storage import legacy
from fundspace.storage.migration import migrate, cleanup_legacy, manifest, MARKER
from fundspace.storage.sqlite_store import SQLiteStore, StorageError


def population(n):
    return {'status':'Pausiert','records':{f'manual:{i:05}': {'name':f'Muster {i:05}', 'form':'AG','town':'Test','purpose':'Synthetischer Kulturzweck','assessments':{'p':{'version':'v2','model':'test:model','model_digest':'synthetic','status':'Geeignet','reason':'Test.'}},'assessment_history':{'p':[{'version':'v1','status':'Wenig geeignet','reason':'Test alt.'}]}} for i in range(n)},'outcomes':{},'progress':{'test':{'cursor':'','pending':[],'done':False}},'processed':0}


def dump(db):
    with sqlite3.connect(db) as c:
        return list(c.iterdump())


def backup(src,dst):
    with sqlite3.connect(src) as a, sqlite3.connect(dst) as b:
        a.backup(b,pages=64)


@pytest.mark.parametrize('n',[100,1000,5000,10000])
def test_bulk_snapshot_migration_and_restore(tmp_path,n):
    root=tmp_path/'legacy'; p=root/'researches'/'r'; p.mkdir(parents=True)
    state=population(n); params={'manual':True,'limit':n}
    pdf=b'%PDF-1.4\nSynthetic fixture only\n'; version=hashlib.sha256(pdf).hexdigest()
    dossier=root/'profiles'/'p'/f'{version}.pdf'; dossier.parent.mkdir(parents=True); dossier.write_bytes(pdf)
    profile={'id':'p','version':version,'name':'Testverein','text':'Testtext'}
    (root/'profiles.json').write_text(json.dumps({'p':profile}))
    (root/'settings.json').write_text(json.dumps({'user':'synthetic'}))
    (p/'parameters.json').write_text(json.dumps(params)); (p/'state.json').write_text(json.dumps(state))
    expected=legacy.state(p); before=manifest(root); start=time.perf_counter(); info=migrate(root); migration=time.perf_counter()-start
    db=SQLiteStore(root/'fundspace.db'); assert info['records']==n and info['assessments']==2*n
    assert db.read_research('r')==(params,expected,0) and db.integrity_check()==(['ok'],[])
    assert manifest(Path(info['backup']))==before
    assert cleanup_legacy(root)==4 and cleanup_legacy(root)==0 and dossier.read_bytes()==pdf
    # Current SQLite snapshot plus external files, not the obsolete migration backup.
    restored=tmp_path/'restored'; restored.mkdir(); start=time.perf_counter()
    backup(db.path,restored/'fundspace.db'); elapsed=time.perf_counter()-start
    shutil.copytree(root/'profiles',restored/'profiles'); shutil.copy2(root/MARKER,restored/MARKER)
    copy=SQLiteStore(restored/'fundspace.db')
    assert copy.integrity_check()==(['ok'],[]) and dump(db.path)==dump(copy.path)
    assert copy.read_research('r')==(params,expected,0) and copy.profiles()=={'p':profile}
    assert manifest(restored/'profiles')==manifest(root/'profiles')
    assert migrate(restored)==info and cleanup_legacy(restored)==0
    print(f'QA_SIZE {n} migration_s={migration:.3f} backup_s={elapsed:.3f} db_bytes={db.path.stat().st_size}')


@pytest.mark.parametrize('committed',[False,True])
def test_abrupt_process_death(tmp_path,committed):
    db=SQLiteStore(tmp_path/'fundspace.db'); s=population(2); db.create_research('r',{},s)
    script='''import os,sys
from fundspace.storage.sqlite_store import SQLiteStore
s=SQLiteStore(sys.argv[1])
with s.transaction(write=True) as c:
    c.execute("UPDATE researches SET revision=revision+1 WHERE id='r'")
    c.execute("UPDATE research_results SET evidence=? WHERE research_id='r' AND record_key='manual:00000'", ('{"name":"new"}',))
    if sys.argv[2]=='True': c.commit()
    os._exit(77)
'''
    env=dict(os.environ,PYTHONPATH=str(Path(__file__).resolve().parents[1]/'src'))
    result=subprocess.run([sys.executable,'-c',script,str(db.path),str(committed)],env=env,timeout=15)
    assert result.returncode==77
    _,fresh,rev=db.read_research('r')
    assert rev==int(committed)
    assert fresh['records']['manual:00000']['name']==('new' if committed else 'Muster 00000')
    assert db.integrity_check()==(['ok'],[])


def test_backup_ignores_uncommitted_write(tmp_path):
    db=SQLiteStore(tmp_path/'fundspace.db'); s=population(3); db.create_research('r',{},s)
    dst=tmp_path/'backup.db'
    with db.transaction(write=True) as c:
        c.execute("UPDATE researches SET revision=1 WHERE id='r'")
        backup(db.path,dst)
        assert SQLiteStore(dst).read_research('r')==({},s,0)
    assert db.revision('r')==1 and SQLiteStore(dst).revision('r')==0


def test_backup_corrupt_copy_detected(tmp_path):
    db=SQLiteStore(tmp_path/'fundspace.db'); db.create_research('r',{},population(5))
    dst=tmp_path/'backup.db'; backup(db.path,dst); dst.write_bytes(b'not a database')
    with pytest.raises(sqlite3.DatabaseError): SQLiteStore(dst).integrity_check()
    assert db.integrity_check()==(['ok'],[])


def test_constraints_and_query_plans(tmp_path):
    db=SQLiteStore(tmp_path/'fundspace.db'); db.create_research('r',{},population(1000))
    with db.transaction() as c:
        for sql,args in [('SELECT evidence FROM research_results WHERE research_id=? AND record_key=?',('r','manual:00001')),('SELECT evidence FROM research_results WHERE research_id=? ORDER BY position',('r',)),('SELECT * FROM assessments WHERE research_id=? ORDER BY record_key,profile_id,kind,ordinal',('r',))]:
            plan=' '.join(row[3] for row in c.execute('EXPLAIN QUERY PLAN '+sql,args)); assert 'SEARCH' in plan; print('QA_PLAN',plan)
        assert c.execute('SELECT COUNT(*) FROM organizations').fetchone()[0]==1000
        assert c.execute('SELECT COUNT(*) FROM assessment_history').fetchone()[0]==1000
    with pytest.raises(sqlite3.IntegrityError):
        with db.transaction(write=True) as c: c.execute("INSERT INTO research_results VALUES ('r','manual:00000',2000,'x','x','x','{}')")
    assert db.integrity_check()==(['ok'],[])


def test_logical_payload_corruption_detected_on_start(tmp_path):
    db=SQLiteStore(tmp_path/'fundspace.db'); db.create_research('r',{},population(2))
    with db.transaction(write=True) as c: c.execute("UPDATE research_results SET evidence='broken JSON' WHERE research_id='r'")
    before=db.path.read_bytes()
    assert db.integrity_check()==(['Ungültige JSON-Nutzlast: research_results.evidence.'],[])
    with pytest.raises(StorageError, match='Integritätsprüfung'):
        migrate(tmp_path)
    with pytest.raises(StorageError, match='JSON-Nutzlast'):
        db.read_research('r')
    assert db.path.read_bytes()==before


def test_profile_version_immutable(tmp_path):
    from fundspace.storage.sqlite_store import ProfileVersionConflict
    from fundspace.services.user_messages import explain
    db=SQLiteStore(tmp_path/'fundspace.db'); p={'id':'p','version':'hash','name':'Test','text':'Original'}
    db.save_profile(p)
    state=population(2)
    for record in state['records'].values(): record['assessments']['p']['version']='hash'
    db.create_research('r',{},state)
    with pytest.raises(ProfileVersionConflict): db.save_profile(dict(p,text='Changed'))
    assert db.profiles()=={'p':p} and db.read_research('r')==({},state,0)
    new=dict(p,version='new',text='New text'); db.save_profile(new)
    before=dump(db.path)
    with pytest.raises(ProfileVersionConflict) as exc:
        db.save_profile(dict(p,text='Changed'))
    assert 'unverändert' in explain(exc.value,'profile')
    assert dump(db.path)==before and db.profiles()=={'p':new}
    assert db.profile_versions('p')['hash']==p and db.read_research('r')==({},state,0)


@pytest.mark.parametrize('table,column,where',[
    ('researches','parameters','1'),('researches','state','1'),
    ('research_results','evidence','1'),('research_progress','payload','1'),
    ('assessments','payload',"kind='history'"),('club_profile_versions','payload',"version='v2'"),
    ('settings','payload',"key='user'"),('register_cache','payload','1'),
    ('request_state','payload','1'),('migration_info','payload','1'),
])
@pytest.mark.parametrize('bad',['not JSON','[]'])
def test_payload_columns_checked(tmp_path,table,column,where,bad):
    db=SQLiteStore(tmp_path/'fundspace.db'); db.create_research('r',{},population(1))
    db.save_profile({'id':'p','version':'v2','name':'Test','text':'Text'})
    db.save_setting('user','synthetic'); db.save_cache('register:1',{'source':'LINDAS','uri':'register:1'},'2026-01-01')
    # v1 is a legitimate SQL NULL placeholder, not a corrupted historical text.
    assert db.profile_versions('p')['v1'] is None and db.integrity_check()==(['ok'],[])
    with db.transaction(write=True) as c:
        assert c.execute(f'UPDATE {table} SET {column}=? WHERE {where}',(bad,)).rowcount>=1
    before=db.path.read_bytes()
    assert db.integrity_check()==([f'Ungültige JSON-Nutzlast: {table}.{column}.'],[])
    with pytest.raises(StorageError,match='Integritätsprüfung'):
        migrate(tmp_path)
    assert db.path.read_bytes()==before


def test_corrupt_backup_payload_blocks_restore_and_cleanup(tmp_path):
    root=tmp_path/'legacy'; p=root/'researches'/'r'; p.mkdir(parents=True)
    (p/'parameters.json').write_text('{}'); (p/'state.json').write_text(json.dumps(population(2)))
    info=migrate(root); db=SQLiteStore(root/'fundspace.db')
    restored=tmp_path/'restored'; shutil.copytree(root,restored)
    copy=SQLiteStore(restored/'fundspace.db')
    with copy.transaction(write=True) as c:
        c.execute("UPDATE assessments SET payload='NaN' WHERE kind='history'")
    before=manifest(restored)
    with pytest.raises(StorageError,match='Integritätsprüfung'): migrate(restored)
    with pytest.raises(StorageError,match='Integritätsprüfung'): cleanup_legacy(restored)
    assert manifest(restored)==before and (restored/'researches'/'r'/'state.json').exists()
    assert db.integrity_check()==(['ok'],[]) and Path(info['backup']).is_dir()


def test_profile_reuse_same_text_rename_and_legacy_placeholder(tmp_path):
    db=SQLiteStore(tmp_path/'fundspace.db'); db.create_research('r',{},population(2))
    assert db.profile_versions('p')=={'v1':None,'v2':None}
    p={'id':'p','version':'v2','name':'Test','text':'Text'}
    db.save_profile(p); db.save_profile(p)
    renamed=dict(p,name='Neuer Name'); db.save_profile(renamed)
    assert db.profiles()=={'p':renamed} and db.profile_versions('p')=={'v1':None,'v2':renamed}
    assert db.read_research('r')==({},population(2),0) and db.integrity_check()==(['ok'],[])


def test_active_profile_missing_payload_is_not_legacy_placeholder(tmp_path):
    db=SQLiteStore(tmp_path/'fundspace.db')
    db.save_profile({'id':'p','version':'v2','name':'Test','text':'Text'})
    with db.transaction(write=True) as c: c.execute('UPDATE club_profile_versions SET payload=NULL')
    assert db.integrity_check()==(['Aktive Profilversion ohne Nutzlast.'],[])
    with pytest.raises(StorageError,match='Integritätsprüfung'): migrate(tmp_path)
