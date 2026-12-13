"""Offline review probes for v0.9.21. Demonstrates open findings, not an acceptance suite.
Historical probe: run only in the original v0.9.21-rc.1 checkout. Not a current regression suite. Synthetic temporary data only.
No network or real Ollama requests; Unix permissions probe is Linux/POSIX-specific.
"""
import os,tempfile,stat,json,threading
from pathlib import Path
from unittest.mock import patch
from fundspace.storage import core
from fundspace.storage.migration import migrate
from fundspace.services import ai,sources,importer

def mode(p): return oct(stat.S_IMODE(p.stat().st_mode))
with tempfile.TemporaryDirectory(prefix='fs-review-synthetic-') as d:
    root=Path(d)/'fundspace'
    with patch.object(core,'ROOT',root),patch('requests.sessions.Session.send',side_effect=AssertionError('Network blocked')):
        old=os.umask(0o022)
        try:
            info=migrate(root)
            print('PERMS',mode(root),mode(root/'fundspace.db'),mode(Path(info['backup'])), mode(root.parent/(root.name+'-backups')))
        finally: os.umask(old)
        db=core.store()
        def prof(id,v): return dict(id=id,name=id,version=v,text='synthetisch '+v)
        db.save_profile(prof('a','v1')); db.save_profile(prof('b','v1'))
        stale=core.load(root/'profiles.json'); db.save_profile(prof('b','v2'))
        stale['a']=prof('a','v2'); core.save(root/'profiles.json',stale)
        print('STALE_PROFILE',db.profiles()['b']['version'],list(db.profile_versions('b')))
        # model metadata from a single discovery, mocked model replacement between requests
        profile=prof('a','v2'); p=core.new_job({'manual':True}); s=core.state(p)
        for k in ['m1','m2']: s['records'][k]={'name':k,'purpose':'Betrieb einer synthetischen Werkstatt','form':'AG'}
        core.persist(p,s)
        seen=[]
        def fake_request(method,path,**kwargs):
            if path=='generate':
                seen.append('digest-old' if not seen else 'digest-new')
                return {'done':True,'done_reason':'stop','response':json.dumps({'status':'Geeignet','reason':'Sponsoring ist denkbar.'})}
            raise AssertionError('unexpected discovery: '+path)
        with patch.object(ai,'_request',side_effect=fake_request):
            ai.run_batch(p,s,['m1','m2'],profile,{'name':core.DEFAULT_MODEL,'digest':'digest-old'})
        res=core.state(p)['records']; print('MODEL_DRIFT',seen,[r['assessments']['a']['model_digest'] for r in res.values()]); print('MODEL_DEFAULT',core.selected_model(),core.assessment_current(res['m2'],profile,res['m2']['assessments']['a']))
        # register progress, mocked all network functions. No real URIs beyond synthetic IDs.
        town={'bfsId':1,'name':'Testort','canton':'ZZ'}; form={'uid':'0101','name':{'de':'AG'}}
        p=core.new_job({'towns':[town],'forms':[form],'all_forms':False,'limit':10})
        uris=[sources.COMPANY+'900000001',sources.COMPANY+'900000002']; calls=[]
        def candidates(town,after='',**kw): calls.append(after); return [u for u in uris if u>after]
        def detail(u): return {'uri':u,'ehraid':u.rsplit('/',1)[-1],'legalSeatId':1,'legalForm':form,'name':'Synthetisch','purpose':'Test','source':'LINDAS','status':'ACTIVE'}
        with patch.object(sources,'candidates',side_effect=candidates),patch.object(sources,'public_detail',side_effect=detail): importer.run(p,None,threading.Event())
        r=core.state(p); print('PROGRESS',r['status'],r['progress'],r['processed'],len(r['records']),len(calls))
        # model response validation semantic limitation, no actual inference
        print('SEMANTIC_FORMAT_ONLY',ai.validate({'status':'Geeignet','reason':'Der Verein hat bereits eine Spende von 10000 Franken erhalten.'}))
