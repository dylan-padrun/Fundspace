"""Synthetic regression tests for the five authorised security corrections."""
import hashlib
import json
import os
import stat
import threading
from pathlib import Path

import pytest
from fundspace.storage import core
from fundspace.storage.migration import migrate
from fundspace.storage.sqlite_store import ProfileUpdateConflict, StorageError
from fundspace.platform_support import PrivateStorageError
from fundspace.services import ai, sources, importer, request_control

P={'id':'p','name':'Testverein','version':'1','text':'Kulturvermittlung'}
INFO={'name':core.DEFAULT_MODEL,'digest':'synthetic-old'}
ANSWER={'status':'suitable','research_needed':None,'reason':'Sponsoring ist denkbar.'}


def _mode(path): return stat.S_IMODE(path.stat().st_mode)


@pytest.mark.skipif(os.name!='posix',reason='POSIX permission bits')
def test_private_existing_and_new_data_under_open_umask(tmp_path):
    old=os.umask(0o022)
    try:
        root=tmp_path/'private'; root.mkdir(mode=0o755)
        root.joinpath('settings.json').write_text('{"user":"synthetic"}')
        info=migrate(root); backup=Path(info['backup'])
        assert _mode(root)==_mode(backup)==_mode(backup.parent)==0o700
        assert _mode(root/'fundspace.db')==_mode(backup/'settings.json')==0o600
        assert _mode(root/'.sqlite-activated')==_mode(tmp_path/'private.migration.lock')==0o600
        # Simulate existing permissions from the previous version, then restart.
        root.chmod(0o755); (root/'fundspace.db').chmod(0o644); backup.chmod(0o755)
        backup.joinpath('settings.json').chmod(0o644)
        migrate(root)
        assert _mode(root)==_mode(backup)==0o700
        assert _mode(root/'fundspace.db')==_mode(backup/'settings.json')==0o600
    finally: os.umask(old)


@pytest.mark.skipif(os.name!='posix',reason='POSIX permission bits')
@pytest.mark.parametrize('kind',['symlink','hardlink','rootlink','backuplink'])
def test_private_permissions_reject_links_without_touching_target(tmp_path,kind):
    root=tmp_path/'new-root'; external=tmp_path/'external'; external.mkdir(mode=0o755)
    target=external/'data'; target.write_text('synthetic'); target.chmod(0o644)
    if kind=='rootlink': root.symlink_to(external,target_is_directory=True)
    else:
        root.mkdir()
        if kind=='backuplink': (tmp_path/'new-root-backups').symlink_to(external,target_is_directory=True)
        elif kind=='symlink': (root/'linked').symlink_to(target)
        else: os.link(target,root/'linked')
    with pytest.raises(PrivateStorageError): migrate(root)
    assert _mode(external)==0o755 and _mode(target)==0o644 and target.read_text()=='synthetic'


def _pdf_profile(key, data, name=None):
    return {'id':key,'name':name or key,'version':hashlib.sha256(data).hexdigest(),'text':data.decode()}


def test_profile_single_update_and_stale_conflict(tmp_path):
    a,b,c=b'synthetic a',b'synthetic b',b'synthetic c'
    p1,p2,q1,q2=(_pdf_profile('p',a),_pdf_profile('p',c),_pdf_profile('q',a),_pdf_profile('q',b))
    core.save_profile_pdf(p1,a,expected=None); core.save_profile_pdf(q1,a,expected=None)
    stale=core.store().profiles()
    core.save_profile_pdf(q2,b,expected=q1)
    core.save_profile_pdf(p2,c,expected=stale['p'])
    assert core.store().profiles()=={'p':p2,'q':q2}
    with pytest.raises(ProfileUpdateConflict): core.save_profile_pdf(q1,a,expected=stale['q'])
    assert core.store().profiles()['q']==q2
    assert len(core.store().profile_versions('q'))==2
    assert (tmp_path/'profiles'/'q'/(q2['version']+'.pdf')).read_bytes()==b
    if os.name=='posix':
        assert _mode(tmp_path/'profiles'/'q')==0o700
        assert _mode(tmp_path/'profiles'/'q'/(q2['version']+'.pdf'))==0o600


def test_profile_pdf_existing_content_is_not_overwritten(tmp_path):
    data=b'synthetic'; p=_pdf_profile('p',data)
    core.save_profile_pdf(p,data,expected=None)
    path=tmp_path/'profiles'/'p'/(p['version']+'.pdf'); stamp=path.stat().st_mtime_ns
    renamed=dict(p,name='Changed name'); core.save_profile_pdf(renamed,data,expected=p)
    assert path.stat().st_mtime_ns==stamp
    path.write_bytes(b'changed')
    with pytest.raises(StorageError): core.save_profile_pdf(p,data,expected=renamed)
    assert core.store().profiles()['p']==renamed and path.read_bytes()==b'changed'


def test_profile_pdf_failure_rolls_back(tmp_path,monkeypatch):
    data=b'synthetic'; p=_pdf_profile('p',data)
    def fail(*args): raise OSError('synthetic PDF failure')
    monkeypatch.setattr(os,'replace',fail)
    with pytest.raises(OSError): core.save_profile_pdf(p,data,expected=None)
    assert core.store().profiles()=={} and not list((tmp_path/'profiles'/'p').iterdir())


def _batch():
    p=core.new_job({'manual':True})
    for key in ('A','B','C'): core.manual(p,key,'AG','Test','Kultur','Test')
    s=core.state(p); return p,s,list(s['records'])


@pytest.mark.parametrize('drift',['before-second','during-second','during-invalid','missing-after'])
def test_model_drift_stops_without_misattribution(monkeypatch,drift):
    p,s,keys=_batch(); calls=[]; digest=INFO['digest']; missing=False
    def request(method,path,**kw):
        nonlocal digest,missing
        if path=='tags': return {'models':[] if missing else [{'name':INFO['name'],'digest':digest,'size':100}]}
        if path=='show': return {'capabilities':['completion']}
        assert path=='generate'; calls.append(path)
        if len(calls)==2:
            if drift=='missing-after': missing=True
            elif drift in ('during-second','during-invalid'): digest='replacement'
            if drift=='during-invalid': return {'done':True,'response':'{}'}
        return {'done':True,'response':json.dumps(ANSWER)}
    monkeypatch.setattr(ai,'_request',request)
    def progress(i,n):
        nonlocal digest
        if i==1 and drift=='before-second': digest='replacement'
    with pytest.raises(ai.AIError): ai.run_batch(p,s,keys,P,INFO,progress)
    fresh=core.state(p)['records']
    assert fresh[keys[0]]['assessments']['p']['model_digest']==INFO['digest']
    assert all('assessments' not in fresh[k] and 'assessment_failures' not in fresh[k] for k in keys[1:])
    assert len(calls)==(1 if drift=='before-second' else 2)
    assert core.selected_model()==INFO


def test_unknown_default_does_not_confirm_existing_digest():
    r={'name':'synthetic','purpose':'Kultur'}
    a=dict(version=P['version'],basis=core.basis(r),rules=core.RULE_VERSION,model=INFO['name'],model_digest=INFO['digest'],status='Geeignet')
    assert core.selected_model()['digest'] is None
    assert not core.assessment_current(r,P,a)
    core.save(core.ROOT/'ai-model.json',INFO)
    assert core.assessment_current(r,P,a)


@pytest.mark.parametrize('interrupted',[False,True])
def test_progress_completed_across_pages_and_towns(monkeypatch,interrupted):
    towns=[{'bfsId':i,'name':f'Testort {i}','canton':'ZZ'} for i in (1,2)]
    form={'uid':'0101','name':{'de':'AG'}}
    p=core.new_job({'towns':towns,'forms':[form],'all_forms':False,'limit':10})
    uris={i:[sources.COMPANY+str(900000000+i*10+j) for j in (1,2,3)] for i in (1,2)}
    lookup={u:i for i,items in uris.items() for u in items}; calls=[]; stop=threading.Event()
    def candidates(t,after='',**kw): return [u for u in uris[t['bfsId']] if u>after][:2]
    def detail(u):
        calls.append(u)
        if interrupted and len(calls)==1: stop.set()
        return {'uri':u,'ehraid':u.rsplit('/',1)[-1],'legalSeatId':lookup[u],'legalForm':form,'name':'Synthetisch','purpose':'Test','source':'LINDAS','status':'ACTIVE'}
    monkeypatch.setattr(sources,'candidates',candidates); monkeypatch.setattr(sources,'public_detail',detail)
    importer.run(p,None,stop)
    if interrupted:
        assert core.state(p)['status']=='Pausiert'; stop.clear(); importer.run(p,None,stop)
    s=core.state(p)
    assert s['status']=='Abgeschlossen' and s['processed']==len(s['records'])==6
    assert len(calls)==len(set(calls))==6
    assert all(s['progress'][str(i)]=={'cursor':uris[i][-1],'pending':[],'done':True} for i in (1,2))


def test_dependency_ranges_exclude_reported_vulnerable_versions():
    from packaging.requirements import Requirement
    reqs={r.name:r for r in map(Requirement,Path('requirements.txt').read_text().splitlines())}
    assert '1.53.0' not in reqs['streamlit'].specifier and '1.54.0' in reqs['streamlit'].specifier
    assert '6.12.1' not in reqs['pypdf'].specifier and '7.1.1' not in reqs['pypdf'].specifier and '7.2.0' in reqs['pypdf'].specifier
