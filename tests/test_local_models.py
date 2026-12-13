import json
import pytest
import requests
from fundspace.services import ai
from fundspace.storage import core
from fundspace.ui import ui_export, assessment_view

A={'name':'qwen3:8b','digest':'old','size':100}
B={'name':'gemma3:12b','digest':'new','size':200}
P={'id':'p','name':'Kulturverein','version':'v1','text':'Kulturvermittlung'}

@pytest.fixture
def local(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    models=[A.copy(),B.copy()]
    calls=[]
    def request(method,path,**kw):
        calls.append((method,path,kw))
        if path=='tags': return {'models':models}
        if path=='show': return {'capabilities':['embedding'] if kw['json']['model']=='embed:latest' else ['completion']}
        if path=='generate': return {'done':True,'response':json.dumps({'status':'suitable','research_needed':None,'reason':'Kulturförderung passt zum Vereinsauftrag.'})}
        pytest.fail('Unexpected endpoint')
    monkeypatch.setattr(ai,'_request',request)
    return models,calls


def test_discovery_filters_and_no_generation(local):
    models,calls=local
    models.extend([{'name':'embed:latest','size':50,'digest':'embed'}, {'name':'cloud:cloud','size':100,'digest':'cloud'}, {'name':'alias','size':100,'digest':'x','remote_host':'https://example.invalid'}, {'name':'zero','size':0,'digest':'z'}, None])
    assert ai.available_models()==[{'name':B['name'],'digest':'new'},{'name':A['name'],'digest':'old'}]
    assert [c[2]['json']['model'] for c in calls if c[1]=='show']==[A['name'],B['name'],'embed:latest']
    assert all(c[1] in ('tags','show') for c in calls)


def test_unknown_capabilities_excluded(local,monkeypatch):
    monkeypatch.setattr(ai,'_request',lambda method,path,**kw: {'models':[A]} if path=='tags' else {})
    assert ai.available_models()==[]
    with pytest.raises(ai.AIError): ai.model_info()


def test_selection_persistent_and_generation_uses_selected(local):
    assert core.selected_model()['name']==A['name']
    info=ai.save_model(B['name'])
    assert core.selected_model()==ai.model_info()==info
    p=core.new_job({}); core.manual(p,'Test','Verein','Ort','Kulturförderung','Test')
    s=core.state(p); keys=list(s['records'])
    assert ai.run_batch(p,s,keys,P,info)==0
    result=core.state(p)['records'][keys[0]]['assessments']['p']
    assert result['model']==B['name'] and result['model_digest']=='new'
    assert [c[2]['json']['model'] for c in local[1] if c[1]=='generate']==[B['name']]


def test_missing_or_replaced_model_no_fallback(local):
    ai.save_model(B['name']); models,calls=local
    models[1]['digest']='replacement'
    with pytest.raises(ai.AIError,match='geändert'): ai.model_info()
    assert core.selected_model()['digest']=='new'
    ai.save_model(B['name']); assert core.selected_model()['digest']=='replacement'
    models.pop()
    with pytest.raises(ai.AIError): ai.model_info()
    with pytest.raises(ai.AIError): ai.save_model('absent')
    assert core.selected_model()['name']==B['name']
    assert all(c[1]!='generate' for c in calls)


def test_switch_stale_history_export_and_failure(local):
    p=core.new_job({}); core.manual(p,'Test','Verein','Ort','Kulturförderung','Test')
    s=core.state(p); k=next(iter(s['records'])); r=s['records'][k]
    info=ai.save_model(A['name']); ai.run_batch(p,s,[k],P,info)
    old=r['assessments']['p'].copy(); cache={}; before=ui_export.prepare(p,s,P,cache)
    ai.save_model(B['name']); assert core.assessment(r,P)['status']=='Bewertung veraltet'
    assert assessment_view.keys(s,P,assessment_view.MODES[2])==[k]
    after=ui_export.prepare(p,s,P,cache); assert before[0]!=after[0]
    import io
    from openpyxl import load_workbook
    assert load_workbook(io.BytesIO(after[1]))['Ergebnisse']['E2'].value=='Bewertung veraltet'
    ai.run_batch(p,s,[k],P,ai.model_info()); assert r['assessment_history']['p']==[old]
    core.store_assessment_failure(r,P,'Testfehler',ai.model_info()); assert core.assessment(r,P)['status']=='Bewertung fehlgeschlagen'
    ai.save_model(A['name']); assert core.assessment(r,P)['status']=='Bewertung veraltet'
    assert not core.assessment_failure(r,P)


def test_model_change_blocked_during_run(local):
    with ai.MODEL_LOCK:
        with pytest.raises(ai.AIError,match='Während'): ai.save_model(B['name'])
    assert not local[1]


def test_unreachable_and_corrupt_config(local,monkeypatch):
    def broken(*a,**k): raise requests.ConnectionError('offline')
    monkeypatch.setattr(ai,'_request',broken)
    with pytest.raises(ai.AIError): ai.available_models()
    core.save(core.ROOT/'ai-model.json',None)
    with pytest.raises(ai.AIError): ai.model_info()
