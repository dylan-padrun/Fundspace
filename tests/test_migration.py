"""One-time migration and live SQLite-path regressions, synthetic files only."""
from copy import deepcopy
from datetime import datetime, timezone, timedelta
import hashlib
import io
import json
import sqlite3
import threading
from pathlib import Path

import pytest
from openpyxl import load_workbook
from fundspace.storage import core, legacy, journal, register_cache
from fundspace.storage.migration import migrate, manifest, MARKER, migration_lock
from fundspace.storage.sqlite_store import SQLiteStore, StorageError, DATABASE_NAME
from fundspace.services import sources, ai, importer, request_control

from test_ai_quality import with_model_metadata

U=sources.COMPANY
P={'id':'p','name':'Testverein','version':'new','text':'Kultur und Bildung'}
INFO={'name':'qwen3:8b','digest':'synthetic'}


def write(root,name,value):
    p=root/name; p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,ensure_ascii=False),encoding='utf8')
    return p


def active(tmp_path,monkeypatch):
    root=tmp_path/'local'; monkeypatch.setattr(core,'ROOT',root)
    migrate(root)
    return root


def fixture(root):
    """A realistic old checkpoint with one durable event after the checkpoint."""
    pdf=b'%PDF-1.4\nsynthetic fixture, never opened as a real document\n'
    version=hashlib.sha256(pdf).hexdigest(); profile=dict(P,version=version)
    write(root,'profiles.json',{'p':profile})
    pdf_path=root/'profiles'/'p'/(version+'.pdf'); pdf_path.parent.mkdir(parents=True); pdf_path.write_bytes(pdf)
    (pdf_path.parent/'old.pdf').write_bytes(b'old synthetic dossier')
    write(root,'settings.json',{'user':'synthetic-user'})
    cats={'towns':[{'bfsId':3340,'name':'Test','canton':'SG'}],'forms':[{'uid':'0106','name':{'de':'AG'}}],'date':'2026-01-01'}
    write(root,'catalogs.json',cats)
    write(root,'connection-status.json',{'ok':True,'date':'2026-01-01'})
    write(root,'ai-model.json',INFO)
    write(root,'request-settings.json',{'mode':'slow','custom_seconds':30})
    req={'last_end':100,'next_at':110,'blocked_until':120}; write(root,'request-protection.json',req)
    uri=U+'1'; second=U+'2'; missing=U+'3'
    raw={'source':'LINDAS','uri':uri,'name':'Test','purpose':'Kultur','legalSeatId':3340,'legalForm':{'uid':'0106'}}
    date=datetime.now(timezone.utc).isoformat()
    write(root,'cache/register-v1/1.json',{'raw':raw,'date':date})
    old={'version':'old','score':75,'reason':'historische Bewertung','rules':'old'}
    rec={'name':'Test','form':'AG','town':'Test','purpose':'Kultur','raw':raw,'source':'LINDAS','date':date,'notes':['Notiz'], 'custom_old_field':{'value':True}}
    rec['assessment_history']={'p':[old]}
    rec['assessments']={'p':{'version':version,'status':'Geeignet','reason':'Kulturförderung.','rules':core.RULE_VERSION,'model':INFO['name'],'model_digest':INFO['digest'],'basis':core.basis(rec)}}
    rec['assessment_failures']={'other':{'version':'unknown','reason':'Testfehler'}}
    params={'towns':cats['towns'],'forms':cats['forms'],'limit':10,'estimated_total':10,'request_config':{'mode':'custom','custom_seconds':17},'unknown_parameter':{'kept':1}}
    path=root/'researches'/'r1'; write(path,'parameters.json',params)
    state={'status':'Pausiert','_seq':1,'progress':{'3340':{'cursor':'','pending':[second,missing],'done':False}},'processed':0,'counters':{},'unknown_meta':[1,2]}
    write(path,'state.json',state)
    journal.append(path/'records.jsonl',{'seq':1,'kind':'baseline','records':{uri:rec}})
    journal.append(path/'records.jsonl',{'seq':2,'kind':'result','town':'3340','uri':second,'cursor':second,'record':{'name':'Zweiter Eintrag','purpose':'Kultur'},'outcome':'downloaded','processed':1,'counters':{'downloaded':1}})
    journal.append(path/'records.jsonl',{'seq':3,'kind':'result','town':'3340','uri':missing,'cursor':missing,'record':None,'outcome':'missing','processed':2,'counters':{'downloaded':1,'missing':1}})
    # A distinct research keeps a distinct snapshot and the same register identity.
    other=root/'researches'/'r2'; write(other,'parameters.json',{'manual':True})
    write(other,'state.json',{'status':'Abgeschlossen','records':{uri:{'name':'Alter Name','purpose':'Alter Zweck'},'manual:x':{'name':'Manuelle Organisation','purpose':'Test'}},'historic':'unbekannt'})
    write(root,'unbekannte-datei.json',{'kept_in_backup':True})
    return {'path':path,'params':params,'profile':profile,'cats':cats,'raw':raw,'date':date,'req':req,'uri':uri,'second':second,'missing':missing}


def test_full_migration_replay_roundtrip_and_originals(tmp_path,monkeypatch):
    root=tmp_path/'local'; monkeypatch.setattr(core,'ROOT',root)
    f=fixture(root); original=manifest(root); expected=legacy.state(f['path']); other=legacy.state(root/'researches'/'r2')
    result=migrate(root); db=core.store()
    assert result['researches']==2 and result['records']==4 and result['assessments']==3
    assert result['profiles']==1 and result['settings']==4 and result['cache_entries']==1
    assert db.integrity_check()==(['ok'],[])
    assert db.read_research('r1')==(f['params'],expected,0)
    assert db.read_research('r2')[1]==other
    assert db.profile_versions('p')['old'] is None
    assert db.profiles()=={'p':f['profile']}
    assert db.setting('user')=='synthetic-user' and db.setting('catalogs')==f['cats']
    assert core.selected_model()==INFO and db.request_state()==f['req']
    assert register_cache.get(f['uri'])==(f['raw'],f['date'])
    assert result['archived_files']==['unbekannte-datei.json']
    assert manifest(Path(result['backup']))==original
    assert all(manifest(root)[k]==v for k,v in original.items())
    assert core.assessment(core.state(f['path'])['records'][f['uri']],f['profile'])['status']=='Geeignet'
    w=load_workbook(io.BytesIO(core.export(f['path'],f['profile'])))
    assert w['Ergebnisse'].max_column==6 and w['Ergebnisse'].max_row==3
    assert w['Bewertungen'].max_row==2
    assert len(core.jobs())==2


def test_repeat_migration_uses_database_not_legacy_files(tmp_path,monkeypatch):
    root=tmp_path/'local'; monkeypatch.setattr(core,'ROOT',root); f=fixture(root)
    info=migrate(root); p=f['path']; core.manual(p,'Neu','AG','Test','Zweck','Test')
    updated=core.state(p)
    write(p,'state.json',{'status':'broken legacy','records':{}})
    assert migrate(root)==info
    assert core.state(p)==updated and len(core.state(p)['records'])==3
    assert len(list((root.parent/(root.name+'-backups')).glob('vor-sqlite-*')))==1


def test_new_writes_only_sqlite_no_legacy_shadow(tmp_path,monkeypatch):
    root=active(tmp_path,monkeypatch)
    p=core.new_job({'manual':True}); core.manual(p,'Organisation','Verein','Test','Kultur','Test')
    core.save(root/'profiles.json',{'p':P}); core.save(root/'ai-model.json',INFO)
    core.save(root/'settings.json',{'user':'synthetic'}); core.save(root/'connection-status.json',{'ok':True,'date':'2026-01-01'})
    core.save(root/'catalogs.json',{'forms':[],'towns':[],'date':'2026-01-01'})
    core.save(root/'request-protection.json',{'next_at':123})
    register_cache.put(U+'1',{'source':'LINDAS','uri':U+'1','name':'Test'},core.now())
    s=core.state(p); k=next(iter(s['records']))
    monkeypatch.setattr(ai,'_request',with_model_metadata(lambda *a,**kw:{'done':True,'response':json.dumps({'status':'suitable','research_needed':None,'reason':'Kulturförderung ist plausibel.'})},INFO))
    ai.run_batch(p,s,[k],P,INFO)
    assert core.state(p)['records'][k]['assessments']['p']['status']=='Geeignet'
    assert not list(root.rglob('*.json')) and not list(root.rglob('*.jsonl')) and not p.exists()
    assert core.jobs()==[p/'state.json']
    assert core.load(root/'profiles.json')=={'p':P}


def test_truncated_journal_warns_and_keeps_confirmed_results(tmp_path,monkeypatch):
    root=tmp_path/'local'; monkeypatch.setattr(core,'ROOT',root); f=fixture(root)
    j=f['path']/'records.jsonl'
    with j.open('ab') as file: file.write(b'{"seq":4')
    orig=j.read_bytes(); info=migrate(root)
    assert any('unvollständige' in w for w in info['warnings'])
    assert core.state(f['path'])['processed']==2 and core.state(f['path'])['journal_warning']
    assert j.read_bytes()==orig and (Path(info['backup'])/j.relative_to(root)).read_bytes()==orig
    s=core.state(f['path']); core.begin_journal(f['path'],s); core.checkpoint(f['path'],s)
    assert not core.state(f['path']).get('journal_warning') and j.read_bytes()==orig


@pytest.mark.parametrize('damage',['bad-json','bad-sequence','missing-journal','secret-setting','bad-cache','bad-pdf','bad-request'])
def test_bad_legacy_input_never_activates(tmp_path,damage):
    root=tmp_path/'local'; f=fixture(root); j=f['path']/'records.jsonl'
    if damage=='bad-json': (f['path']/'state.json').write_text('{broken',encoding='utf8')
    elif damage=='bad-sequence': journal.append(j,{'seq':9,'kind':'updates','records':{}})
    elif damage=='missing-journal': j.unlink()
    elif damage=='secret-setting': write(root,'settings.json',{'user':'synthetic','password':'not-a-real-secret'})
    elif damage=='bad-cache': write(root,'cache/register-v1/1.json',{'raw':{'uri':U+'2'},'date':f['date']})
    elif damage=='bad-pdf': next((root/'profiles'/'p').glob(f"{f['profile']['version']}.pdf")).write_bytes(b'changed')
    else: write(root,'request-protection.json',None)
    original=manifest(root)
    with pytest.raises((ValueError,TypeError,KeyError,AttributeError,sqlite3.Error)):
        migrate(root)
    assert not (root/DATABASE_NAME).exists() and not (root/MARKER).exists()
    assert manifest(root)==original
    backup=next((root.parent/(root.name+'-backups')).glob('vor-sqlite-*'))
    assert manifest(backup)==original


def test_staging_failure_retry_preserves_backup(tmp_path,monkeypatch):
    root=tmp_path/'local'; fixture(root); original=manifest(root)
    original_create=SQLiteStore.create_research
    def fail(*a,**kw): raise OSError('synthetic failure')
    monkeypatch.setattr(SQLiteStore,'create_research',fail)
    with pytest.raises(OSError): migrate(root)
    assert manifest(root)==original and not (root/DATABASE_NAME).exists()
    monkeypatch.setattr(SQLiteStore,'create_research',original_create)
    assert migrate(root)['researches']==2
    assert len(list((root.parent/(root.name+'-backups')).glob('vor-sqlite-*')))==2


def test_detect_source_change_during_migration(tmp_path,monkeypatch):
    root=tmp_path/'local'; fixture(root)
    original=SQLiteStore.integrity_check
    def concurrent(db):
        write(root,'new-original.json',{'concurrent':True})
        return original(db)
    monkeypatch.setattr(SQLiteStore,'integrity_check',concurrent)
    with pytest.raises(StorageError,match='geändert'): migrate(root)
    assert not (root/DATABASE_NAME).exists()
    assert (root/'new-original.json').exists()


def test_missing_active_database_no_stale_reimport(tmp_path,monkeypatch):
    root=active(tmp_path,monkeypatch)
    p=core.new_job({}); (root/DATABASE_NAME).unlink()
    with pytest.raises(StorageError,match='fehlt'): migrate(root)
    with pytest.raises(sqlite3.Error): core.state(p)
    assert not (root/DATABASE_NAME).exists()


def test_foreign_db_or_unverified_staging_never_activated(tmp_path):
    root=tmp_path/'local'; root.mkdir()
    db=SQLiteStore(root/DATABASE_NAME); db.initialize()
    with pytest.raises(StorageError,match='bestätigten'): migrate(root)
    assert not (root/MARKER).exists() and db.research_ids()==[]


def test_migration_lock_rejects_second_process(tmp_path):
    root=tmp_path/'local'
    with migration_lock(root), pytest.raises(StorageError,match='bereits'):
        migrate(root)


def test_legacy_request_deadline_when_no_global_state(tmp_path,monkeypatch):
    root=tmp_path/'local'; monkeypatch.setattr(core,'ROOT',root)
    deadline=datetime.now(timezone.utc)+timedelta(hours=1)
    p=root/'researches'/'r'; write(p,'parameters.json',{}); write(p,'state.json',{'status':'Pausiert','records':{},'retry_until':deadline.isoformat()})
    migrate(root)
    assert request_control.blocked_until()==deadline.timestamp()
    with pytest.raises(request_control.Cooldown): request_control.send(lambda:pytest.fail('no register calls'),30)


def test_sqlite_result_and_progress_atomic_rollback(tmp_path,monkeypatch):
    root=active(tmp_path,monkeypatch); p=core.new_job({}); s=core.state(p)
    s['progress']={'3340':{'cursor':'','done':False,'pending':[U+'1']}}; core.checkpoint(p,s)
    before=deepcopy(s); other=core.state(p)
    with pytest.raises(StorageError): core.commit_result(p,s,'3340',U+'1',{'assessments':{'p':'invalid'}},'downloaded')
    assert core.state(p)==before and s==before
    core.commit_result(p,s,'3340',U+'1',{'name':'Test'},'downloaded')
    assert core.state(p)==s and s['processed']==1 and not s['progress']['3340']['pending']
    with pytest.raises(StorageError,match='gleichzeitig'): core.checkpoint(p,other)
    assert core.state(p)==s and core.store().integrity_check()==(['ok'],[])


def test_incremental_assessment_no_snapshot_replace_and_history(tmp_path,monkeypatch):
    root=active(tmp_path,monkeypatch); p=core.new_job({}); core.save(root/'ai-model.json',INFO); core.save(root/'profiles.json',{'p':P})
    for name in ('A','B','C'): core.manual(p,name,'AG','Test','Kultur','Test')
    s=core.state(p); keys=list(s['records']); before=deepcopy(s['records'][keys[2]])
    monkeypatch.setattr(SQLiteStore,'replace_research',lambda *a,**kw:pytest.fail('No full snapshot write'))
    monkeypatch.setattr(ai,'_request',with_model_metadata(lambda *a,**kw:{'done':True,'response':json.dumps({'status':'suitable','research_needed':None,'reason':'Kulturförderung ist plausibel.'})},INFO))
    stale=core.state(p); ai.run_batch(p,s,keys[:2],P,INFO)
    old=deepcopy(s['records'][keys[0]]['assessments']['p'])
    ai.run_batch(p,s,keys[:1],P,INFO)
    fresh=core.state(p)
    assert fresh['records'][keys[0]]['assessment_history']['p']==[old]
    assert fresh['records'][keys[2]]==before
    with pytest.raises(StorageError,match='gleichzeitig'): core.persist(p,stale,keys[2])
    assert core.state(p)==fresh


def test_migration_does_not_touch_network_or_inference(tmp_path,monkeypatch):
    root=tmp_path/'local'; fixture(root)
    monkeypatch.setattr(ai,'_request',lambda *a,**kw:pytest.fail('no inference'))
    monkeypatch.setattr(sources,'query',lambda *a,**kw:pytest.fail('no queries'))
    monkeypatch.setattr(sources,'public_detail',lambda *a,**kw:pytest.fail('no queries'))
    assert migrate(root)['verified']

@pytest.mark.parametrize('damage',['missing','invalid'])
def test_active_request_state_corruption_fails_closed(tmp_path,monkeypatch,damage):
    root=active(tmp_path,monkeypatch)
    with core.store().transaction(write=True) as conn:
        if damage=='missing': conn.execute('DELETE FROM request_state')
        else: conn.execute('UPDATE request_state SET payload=?',('null',))
    with pytest.raises(ValueError):
        request_control.send(lambda:pytest.fail('no unsafe request'),30)


def test_profile_edit_retains_known_versions_and_marks_assessments_stale(tmp_path,monkeypatch):
    root=active(tmp_path,monkeypatch); p=core.new_job({}); core.manual(p,'Test','AG','Test','Kultur','Test')
    core.save(root/'profiles.json',{'p':P}); core.save(root/'ai-model.json',INFO)
    s=core.state(p); k=next(iter(s['records']))
    monkeypatch.setattr(ai,'_request',with_model_metadata(lambda *a,**kw:{'done':True,'response':json.dumps({'status':'suitable','research_needed':None,'reason':'Kulturförderung ist plausibel.'})},INFO))
    ai.run_batch(p,s,[k],P,INFO); old=deepcopy(core.state(p)['records'][k])
    newer=dict(P,version='newer',text='Anderer Zweck')
    core.save(root/'profiles.json',{'p':newer})
    assert core.store().profile_versions('p')=={P['version']:P,newer['version']:newer}
    assert core.state(p)['records'][k]==old and core.assessment(old,newer)['status']=='Bewertung veraltet'


def test_cleanup_imported_legacy_only_and_preserves_backup(tmp_path,monkeypatch):
    from fundspace.storage.migration import cleanup_legacy
    root=tmp_path/'local'; monkeypatch.setattr(core,'ROOT',root); f=fixture(root)
    original=manifest(root); info=migrate(root); before=core.state(f['path'])
    core.manual(f['path'],'Neu','AG','Test','Zweck','Test'); current=core.state(f['path'])
    assert current!=before
    expected={n for n in original if Path(n).suffix in ('.json','.jsonl') and n not in info['archived_files']}
    assert cleanup_legacy(root)==len(expected)
    assert all(not (root/n).exists() for n in expected)
    assert (root/'unbekannte-datei.json').is_file()
    assert manifest(Path(info['backup']))==original
    assert all((root/n).is_file() for n in original if n.endswith('.pdf'))
    assert core.state(f['path'])==current and cleanup_legacy(root)==0
    assert migrate(root)==info


@pytest.mark.parametrize('damage',['changed-original','missing-backup','changed-backup','bad-db','missing-db'])
def test_cleanup_protects_originals_on_unverified_state(tmp_path,monkeypatch,damage):
    from fundspace.storage.migration import cleanup_legacy
    root=tmp_path/'local'; f=fixture(root); info=migrate(root)
    if damage=='changed-original': write(root,'settings.json',{'user':'changed'})
    elif damage=='missing-backup': (Path(info['backup'])/'settings.json').unlink()
    elif damage=='changed-backup': write(Path(info['backup']),'settings.json',{'user':'changed'})
    elif damage=='bad-db': monkeypatch.setattr(SQLiteStore,'integrity_check',lambda self:(['bad'],[]))
    else: (root/DATABASE_NAME).unlink()
    originals={n:v for n,v in manifest(root).items() if Path(n).suffix in ('.json','.jsonl')}
    with pytest.raises((StorageError,OSError,sqlite3.Error)): cleanup_legacy(root)
    assert all(manifest(root)[n]==v for n,v in originals.items())


def test_cleanup_does_not_follow_legacy_symlink(tmp_path):
    from fundspace.storage.migration import cleanup_legacy
    root=tmp_path/'local'; fixture(root); migrate(root)
    external=write(tmp_path,'outside.json',{'user':'outside'})
    p=root/'settings.json'; p.unlink()
    try: p.symlink_to(external)
    except OSError: pytest.skip('Symlinks nicht verfügbar')
    with pytest.raises(StorageError,match='Verknüpfung'): cleanup_legacy(root)
    assert external.is_file() and p.is_symlink()


def test_launcher_cleans_previously_migrated_data(tmp_path,monkeypatch):
    from fundspace.storage.migration import main
    root=tmp_path/'local'; monkeypatch.setattr(core,'ROOT',root); f=fixture(root)
    info=migrate(root); assert (f['path']/'state.json').exists()
    assert main()==0
    assert not (f['path']/'state.json').exists()
    assert Path(info['backup']).is_dir()
    assert len(core.state(f['path'])['records'])==2


@pytest.mark.parametrize('offset', [-60, 60])
def test_migration_retains_later_cooldown(tmp_path, offset):
    root = tmp_path / 'local'
    deadline = datetime.now(timezone.utc) + timedelta(hours=1)
    p = root / 'researches' / 'r'
    write(p, 'parameters.json', {})
    write(p, 'state.json', dict(status='Pausiert', records={}, retry_until=deadline.isoformat()))
    write(root, 'request-protection.json', dict(next_at=42, blocked_until=deadline.timestamp()+offset))
    migrate(root)
    assert SQLiteStore(root / DATABASE_NAME).request_state() == dict(
        next_at=42, blocked_until=deadline.timestamp()+max(0, offset))
