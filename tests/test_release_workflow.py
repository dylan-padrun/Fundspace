"""Offline integration across actual adapters, journal, local AI and XLSX export."""
import io
import json
import datetime

import requests
from openpyxl import load_workbook

from fundspace.services import ai, importer, request_control as rc, sources
from fundspace.storage import core


def test_register_pause_resume_assess_and_export(tmp_path, monkeypatch):
    monkeypatch.setattr(core, 'ROOT', tmp_path)
    class Clock:
        now = 1_800_000_000.0
        def time(self): return self.now
        def sleep(self, seconds): self.now += seconds
    clock = Clock()
    monkeypatch.setattr(rc, 'time', clock)
    class FakeDateTime(datetime.datetime):
        @classmethod
        def now(cls, tz=None): return cls.fromtimestamp(clock.time(), tz)
    monkeypatch.setattr(datetime, 'datetime', FakeDateTime)
    class Stop:
        def is_set(self): return False
        def wait(self, seconds): clock.sleep(seconds); return False
    town = {'bfsId':3340,'name':'Testgemeinde','canton':'SG'}
    form = {'uid':'0106','name':{'de':'Aktiengesellschaft'}}
    one, two = (sources.COMPANY+str(i) for i in (1,2))
    calls=[]
    paused=False
    def bindings(**fields):
        return {k:{'value':v} for k,v in fields.items()}
    def post(url, **kw):
        nonlocal paused
        assert url==sources.SPARQL and not kw['allow_redirects']
        query=kw['data']['query']; calls.append((clock.time(),query))
        response=requests.Response(); response.url=url; response.status_code=200
        if 'COUNT(DISTINCT' in query: rows=[bindings(total='2')]
        elif 'SELECT DISTINCT ?company WHERE' in query: rows=[bindings(company=one),bindings(company=two)]
        else:
            uri=two if '<'+two+'>' in query else one
            if uri==two and not paused:
                paused=True; response.status_code=429; response.headers['Retry-After']='120'; return response
            rows=[bindings(company=uri,municipality=sources.MUNICIPALITY+'3340',type=sources.LEGAL_FORM+'0106',legalName='Test '+uri[-1],purpose='Buchhandel und Kulturvermittlung')]
        response.json=lambda:{'results':{'bindings':rows}}
        return response
    monkeypatch.setattr(requests,'post',post)
    count=sources.count([town],[form]); assert count==2
    p=core.new_job({'towns':[town],'forms':[form],'limit':count,'estimated_total':count})
    importer.run(p,None,Stop())
    state=core.state(p)
    assert state['status']=='Pausiert' and list(state['records'])==[one]
    deadline=rc.blocked_until(); assert deadline==clock.time()+120
    importer.run(p,None,Stop()); assert len(calls)==4
    # Advance both clocks to the persisted server deadline.
    clock.now=deadline
    importer.run(p,None,Stop())
    state=core.state(p)
    assert state['status']=='Limit erreicht' and state['processed']==2
    assert list(state['records'])==[one,two] and len(calls)==5
    assert all(b[0]-a[0]>=10 for a,b in zip(calls,calls[1:]))
    profile={'id':'test','version':'v1','name':'Testverein','text':'Kulturelle Bildung für Kinder.'}
    def local_model(method,path,**kw):
        assert path=='generate' and method=='POST'
        return {'done':True,'response':json.dumps({'status':'suitable','research_needed':None,'reason':'Der Buchhandel bietet einen plausiblen Sponsoringansatz.'})}
    from test_ai_quality import with_model_metadata
    monkeypatch.setattr(ai,'_request',with_model_metadata(local_model,{'name':ai.MODEL,'digest':'synthetic'}))
    assert ai.run_batch(p,state,list(state['records']),profile,{'name':ai.MODEL,'digest':'synthetic'})==0
    fresh=core.state(p)
    assert all(core.assessment(r,profile)['status']=='Geeignet' for r in fresh['records'].values())
    w=load_workbook(io.BytesIO(core.export(p,profile)))
    assert w['Ergebnisse'].max_column==6 and w['Ergebnisse'].max_row==3
    assert w['Bewertungen'].sheet_state=='hidden'
    assert all(row[4]=='Geeignet' for row in w['Ergebnisse'].iter_rows(min_row=2,values_only=True))
    assert len(calls)==5  # local AI and export do not touch the register
