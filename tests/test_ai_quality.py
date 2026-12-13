"""Offline synthetic model replies and reviewed reference scenarios."""
import io,json
import pytest
import requests
from pypdf import PdfWriter
from openpyxl import load_workbook
from fundspace.services import ai, assessment_rules as rules
from fundspace.storage import core
from fundspace.ui.research_view import assessment_keys

RECORD={'name':'Beispiel GmbH','form':'GmbH','town':'Beispielort','purpose':'Angebote für Kinder und Familien.','raw':{'private':'not-in-prompt'},'notes':[{'text':'not-in-prompt'}]}
PROFILE={'id':'p','version':'v1','text':'Kulturelle Bildung für Kinder. Region Beispielort. Keine Partnerschaften mit kinderunverträglichen Tätigkeitsbereichen.'}
INFO={'name':ai.MODEL,'digest':'synthetic-model-digest'}

ANSWER={'status':'suitable','research_needed':None,'reason':'Angebote für Kinder und Familien sprechen eine passende Zielgruppe an.'}
EXPECTED='Geeignet'

def with_model_metadata(request, info=INFO):
    def wrapped(method, path, **kwargs):
        if path=='tags': return {'models':[{**info,'size':100}]}
        if path=='show': return {'capabilities':['completion']}
        return request(method,path,**kwargs)
    return wrapped


def mock_generate(monkeypatch, answer=ANSWER):
    calls=[]
    def request(method,path,**kwargs):
        calls.append((method,path,kwargs))
        return {'done':True,'done_reason':'stop','response':json.dumps(answer)}
    monkeypatch.setattr(ai,'_request',with_model_metadata(request))
    return calls


def test_verified_sources_and_whitelist(monkeypatch):
    calls=mock_generate(monkeypatch)
    a=ai.evaluate(RECORD,PROFILE,info=INFO)
    assert a['status']==EXPECTED and a['model_digest']==INFO['digest'] and a['rules']==ai.RULE_VERSION
    assert a['basis']==core.basis(RECORD) and a['version']=='v1'
    assert len(calls)==1 and calls[0][:2]==('POST','generate')
    sent=calls[0][2]['json']; assert sent['format']==ai.SCHEMA and not sent['stream']
    assert set(json.loads(sent['prompt'])['organisation'])=={'name','form','purpose','town'}
    assert 'not-in-prompt' not in sent['prompt']
    assert not ({'score','criteria','organisation_quote','profile_quote'} & a.keys())
    assert a['reason']==ANSWER['reason']


@pytest.mark.parametrize('answer',[{}, {'status':True,'reason':'Test.'}, {'status':'Bewertet','reason':'Test.'},
    {'status':'suitable','research_needed':None,'reason':''}, {'status':'suitable','research_needed':None,'reason':'A. B. C.'},
    {'status':'suitable','research_needed':None,'reason':'A\nBeleg: Test.'}, {'status':'suitable','research_needed':None,'reason':'x'*321},
    {**ANSWER,'score':100}, {**ANSWER,'organisation_quote':'Zitat'}, {'status':'Nicht bewertet','reason':'Test.'}])
def test_malformed_model_output_retried_once(monkeypatch,answer):
    calls=mock_generate(monkeypatch,answer)
    with pytest.raises(ai.RecordAIError,match='Erstversuch:.*Korrektur:'):
        ai.evaluate(RECORD,PROFILE,info=INFO)
    assert len(calls)==2 and 'ungültig' in calls[1][2]['json']['system']
    assert calls[1][2]['json']['format']['required']==['status','reason','research_needed']


def test_correction_succeeds(monkeypatch):
    calls=[]
    def request(*args,**kwargs):
        calls.append(kwargs)
        return {'done':True,'response':json.dumps({'score':101} if len(calls)==1 else ANSWER)}
    monkeypatch.setattr(ai,'_request',with_model_metadata(request))
    a=ai.evaluate(RECORD,PROFILE,info=INFO)
    assert a['status']==EXPECTED and len(calls)==2
    assert a['diagnostics']['corrected'] and 'Status' in a['diagnostics']['initial_error']


@pytest.mark.parametrize('purpose', ['Teilnahme an Glücksspielen aller Art, insbesondere an Sportwetten.', 'Teilnahme an Glücksspielen, insbesondere am Casinospiel.', 'Betrieb eines Casinos.', 'Teilnahme an Sportwetten '+('und weiteren Aktivitäten '*30)+'.'])
def test_gambling_context_is_delegated_to_model(monkeypatch,purpose):
    calls=mock_generate(monkeypatch,{'status':'unsuitable','reason':'Glücksspieltätigkeit widerspricht der Vereinsregel.','research_needed':None})
    a=ai.evaluate({**RECORD,'purpose':purpose},PROFILE,info=INFO)
    assert a['status']=='Nicht geeignet' and len(calls)==1
    assert not ({'score','criteria','organisation_quote','profile_quote'} & a.keys())


@pytest.mark.parametrize('purpose',['Prävention von Spielsucht und Beratung zu Sportwetten.','Keine Teilnahme an Sportwetten.','Betrieb eines Casinos ist nicht Vereinszweck.'])
def test_ambiguous_prevention_not_excluded(monkeypatch,purpose):
    calls=mock_generate(monkeypatch,{'status':'needs_review','reason':'Die finanzielle Förderpassung ist unklar.','research_needed':'Tatsächliche Tätigkeit klären.'})
    a=ai.evaluate({**RECORD,'purpose':purpose},PROFILE,info=INFO)
    assert a['status']=='Weitere Abklärung erforderlich' and len(calls)==1


def test_no_global_gambling_exclusion(monkeypatch):
    calls=mock_generate(monkeypatch,{'status':'needs_review','reason':'Ein gemeinsames Interesse ist nicht geklärt.','research_needed':'Externe Förderung klären.'})
    a=ai.evaluate({**RECORD,'purpose':'Teilnahme an Sportwetten.'},{**PROFILE,'text':'Erwachsenensport.'},info=INFO)
    assert a['status']=='Weitere Abklärung erforderlich' and len(calls)==1


def test_custom_profile_rule(monkeypatch):
    calls=mock_generate(monkeypatch)
    a=ai.evaluate({**RECORD,'purpose':'Herstellung von Tabakwaren.'},{**PROFILE,'text':'Kultur.\nAusschluss: Herstellung von Tabakwaren'},info=INFO)
    assert a['status']=='Nicht geeignet' and not calls


def test_missing_purpose_does_not_generate(monkeypatch):
    calls=mock_generate(monkeypatch)
    a=ai.evaluate({**RECORD,'purpose':''},PROFILE,info=INFO)
    assert a['status']=='Weitere Abklärung erforderlich' and not calls


def test_missing_model_and_cloud_rejected(monkeypatch):
    for models in ([],[{'name':ai.MODEL,'size':1,'digest':'d','remote_host':'external'}]):
        monkeypatch.setattr(ai,'_request',lambda *a,**k:{'models':models})
        with pytest.raises(ai.AIError): ai.model_info()
    monkeypatch.setattr(ai,'_request',lambda method,path,**k: {'models':[{'name':ai.MODEL,'size':100,'digest':'d'}]} if path=='tags' else {'capabilities':['completion']})
    assert ai.model_info()=={'name':ai.MODEL,'digest':'d'}
    with pytest.raises(ai.AIError): ai.model_info('cloud-model')


def test_unfinished_response(monkeypatch):
    monkeypatch.setattr(ai,'_request',with_model_metadata(lambda *a,**k:{'done':False,'response':json.dumps(ANSWER)}))
    with pytest.raises(ai.RecordAIError): ai.evaluate(RECORD,PROFILE,info=INFO)


def test_overlong_profile_not_silently_cut(monkeypatch):
    calls=mock_generate(monkeypatch)
    with pytest.raises(ai.AIError,match='Vereinsprofil zu lang'): ai.evaluate(RECORD,{**PROFILE,'text':'x'*17000},info=INFO)
    assert not calls


def test_blank_pdf_rejected():
    b=io.BytesIO(); w=PdfWriter(); w.add_blank_page(width=100,height=100);w.write(b)
    with pytest.raises(ValueError,match='lesbaren Text'): ai.pdf_text(b.getvalue())


def test_profile_history_journal_and_export(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path); mock_generate(monkeypatch)
    core.save(core.ROOT/'ai-model.json',INFO)
    p=core.new_job({'manual':True}); core.manual(p,RECORD['name'],RECORD['form'],RECORD['town'],RECORD['purpose'],'Test')
    s=core.state(p); core.begin_journal(p,s); key=next(iter(s['records'])); r=s['records'][key]
    a=ai.evaluate(r,PROFILE,info=INFO); old={**a,'rules':'fundraising-contact-v1-experimental','score':99}; r['assessments']={'p':old}; core.persist(p,s)
    assert assessment_keys(s,PROFILE,False,stale_only=True)==[key]
    assert core.rows(s,PROFILE)[0][4]=='Bewertung veraltet'
    w=load_workbook(io.BytesIO(core.export(p,PROFILE))); assert w['Bewertungen']['D2'].value=='Bewertung veraltet' and w['Bewertungen']['K2'].value=='Veraltet'
    other={**PROFILE,'id':'other'}; b=ai.evaluate(r,other,info=INFO);core.store_assessment(r,other,b);core.persist(p,s)
    core.store_assessment(r,PROFILE,a);core.persist(p,s)
    newer={**PROFILE,'version':'v2'}
    assert assessment_keys(s,newer,False,stale_only=True)==[key]
    c=ai.evaluate(r,newer,info=INFO);core.store_assessment(r,newer,c);core.persist(p,s)
    saved=core.state(p); rr=saved['records'][key]
    assert rr['assessment_history']['p'][0]==old and rr['assessments']['other']==b
    assert core.basis(rr)==a['basis'] and not assessment_keys(saved,newer,False,stale_only=True)
    w=load_workbook(io.BytesIO(core.export(p,newer))); assert w['Ergebnisse'].max_column==6
    assert w['Ergebnisse']['E2'].value==EXPECTED and w['Ergebnisse']['F2'].value==ANSWER['reason']
    assert w['Bewertungen'].sheet_state=='hidden' and w['Bewertungen']['C2'].value=='v2'
    assert w['Bewertungen']['G2'].value==INFO['digest'] and w['Bewertungen'].max_row==2


def make_batch(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path); p=core.new_job({'manual':True})
    for name in ['A','B','C']: core.manual(p,name,RECORD['form'],RECORD['town'],RECORD['purpose'],'Test')
    s=core.state(p); core.begin_journal(p,s)
    return p,s,list(s['records'])


def test_batch_skips_invalid_and_retryable(tmp_path,monkeypatch):
    p,s,keys=make_batch(tmp_path,monkeypatch)
    def request(*args,**kwargs):
        name=json.loads(kwargs['json']['prompt'])['organisation']['name']
        return {'done':True,'response':json.dumps({'score':101} if name=='B' else ANSWER)}
    monkeypatch.setattr(ai,'_request',with_model_metadata(request))
    progress=[]; assert ai.run_batch(p,s,keys,PROFILE,INFO,lambda i,n:progress.append(i))==1
    saved=core.state(p); assert progress==[1,2,3]
    assert core.rows(saved,PROFILE)[-1][4]=='Bewertung fehlgeschlagen'
    assert not assessment_keys(saved,PROFILE,True)
    assert core.assessment_failure(saved['records'][keys[1]],PROFILE)
    assert core.basis(saved['records'][keys[1]])==core.basis(s['records'][keys[1]])
    mock_generate(monkeypatch)
    assert ai.run_batch(p,saved,[keys[1]],PROFILE,INFO)==0
    assert not assessment_keys(core.state(p),PROFILE,True)


def test_batch_connection_failure_stops(tmp_path,monkeypatch):
    p,s,keys=make_batch(tmp_path,monkeypatch)
    def request(*args,**kwargs):
        name=json.loads(kwargs['json']['prompt'])['organisation']['name']
        if name=='B': raise requests.ConnectionError('test')
        return {'done':True,'response':json.dumps(ANSWER)}
    monkeypatch.setattr(ai,'_request',with_model_metadata(request))
    with pytest.raises(ai.AIError,match='unterbrochen'): ai.run_batch(p,s,keys,PROFILE,INFO)
    saved=core.state(p); assert assessment_keys(saved,PROFILE,True)==keys[1:]


def test_storage_failure_stops_batch(tmp_path,monkeypatch):
    p,s,keys=make_batch(tmp_path,monkeypatch)
    calls=mock_generate(monkeypatch)
    def fail(*args): raise OSError('synthetic failure')
    monkeypatch.setattr(core,'persist',fail)
    with pytest.raises(OSError): ai.run_batch(p,s,keys,PROFILE,INFO)
    assert len(calls)==1 and assessment_keys(core.state(p),PROFILE,True)==keys


def test_failed_reassessment_hides_previous_score(tmp_path,monkeypatch):
    p,s,keys=make_batch(tmp_path,monkeypatch)
    mock_generate(monkeypatch)
    ai.run_batch(p,s,[keys[0]],PROFILE,INFO)
    previous=s['records'][keys[0]]['assessments']['p'].copy()
    mock_generate(monkeypatch,{'score':101})
    assert ai.run_batch(p,s,[keys[0]],PROFILE,INFO)==1
    saved=core.state(p); r=saved['records'][keys[0]]
    assert core.assessment(r,PROFILE)['status']=='Bewertung fehlgeschlagen' and r['assessments']['p']==previous
    assert keys[0] not in assessment_keys(saved,PROFILE,True)
    w=load_workbook(io.BytesIO(core.export(p,PROFILE)))
    assert w['Bewertungen']['D2'].value=='Bewertung fehlgeschlagen'
