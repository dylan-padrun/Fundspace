"""New contract, historic data and controlled comparison. All replies are synthetic."""
import io
import json
import copy
import pytest
from openpyxl import load_workbook
from fundspace.services import ai, assessment_rules as rules
from fundspace.storage import core
from fundspace.services.views import assessment as view
from test_ai_quality import RECORD, PROFILE, INFO, mock_generate
from test_ai_assessment_qa import qa

@pytest.mark.parametrize('status,needed', [('suitable','Abklären.'), ('unsuitable','Abklären.'), ('needs_review',None), ('needs_review',' '), ('needs_review',False), ('needs_review','X'*241), ('needs_review','A\nB'), ('Wenig geeignet',None), ('Geeignet',None)])
def test_invalid_status_or_research_question(status,needed):
    with pytest.raises(ai.RecordAIError):
        ai.validate({'status':status,'reason':'Fachliche Begründung.','research_needed':needed})

@pytest.mark.parametrize('code,label,needed',[('suitable','Geeignet',None),('unsuitable','Nicht geeignet',None),('needs_review','Weitere Abklärung erforderlich','Externe Beiträge klären.')])
def test_status_code_display_mapping(code,label,needed):
    assert ai.validate({'status':code,'reason':'Fachliche Begründung.','research_needed':needed})=={'status':label,'reason':'Fachliche Begründung.','research_needed':needed}

@pytest.mark.parametrize('purpose', ['Kein Betrieb eines Casinos', 'Betrieb eines Casinos ist ausgeschlossen', 'Prävention zum Betrieb eines Casinos', 'Betrieb eines Casinos; zusätzlich Buchhandel', 'Betrieb eines Casinos für Forschung'])
def test_contextual_exclusion_never_substring(purpose):
    assert rules.exclusion(purpose,'Fiktiver Verein.\nAusschluss: Betrieb eines Casinos') is None


def test_explicit_exclusion_requires_profile_and_full_purpose():
    assert rules.exclusion('Betrieb eines Casinos.','Fiktiver Verein.\nAusschluss: Betrieb eines Casinos')[0]=='Nicht geeignet'
    assert rules.exclusion('Betrieb eines Casinos.','Fiktiver Verein.') is None


def test_old_four_categories_not_relabelled_and_reassessment_preserves_history(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    core.save(tmp_path/'ai-model.json',INFO)
    p=core.new_job({'manual':True}); core.manual(p,RECORD['name'],RECORD['form'],RECORD['town'],RECORD['purpose'],'Synthetisch')
    s=core.state(p); k=next(iter(s['records'])); r=s['records'][k]
    old={'status':'Wenig geeignet','reason':'Originalbegründung.','version':PROFILE['version'],'basis':core.basis(r),'rules':'fundraising-qualitative-v2','model':INFO['name'],'model_digest':INFO['digest']}
    r['assessments']={PROFILE['id']:copy.deepcopy(old)}; core.persist(p,s,k)
    snapshot=core.state(p); r=snapshot['records'][k]
    assert core.assessment(r,PROFILE)['status']=='Bewertung veraltet'
    assert r['assessments']['p']==old and view.keys(snapshot,PROFILE,view.MODES[2])==[k]
    assert view.counts(snapshot,PROFILE)['stale']==1 and 'low' not in view.counts(snapshot,PROFILE)
    w=load_workbook(io.BytesIO(core.export(p,PROFILE)))
    assert w['Ergebnisse']['E2'].value=='Bewertung veraltet' and w['Ergebnisse'].max_column==6
    mock_generate(monkeypatch,{'status':'needs_review','reason':'Externe Förderung von Kinderkultur ist unklar.','research_needed':'Externe Förderbeiträge prüfen.'})
    assert ai.run_batch(p,snapshot,[k],PROFILE,INFO)==0
    saved=core.state(p)['records'][k]; a=core.assessment(saved,PROFILE)
    assert a['status']=='Weitere Abklärung erforderlich' and saved['assessment_history']['p']==[old]
    w=load_workbook(io.BytesIO(core.export(p,PROFILE)))
    assert w['Ergebnisse'].max_column==6
    assert w['Ergebnisse']['F2'].value.endswith('Abklärung: Externe Förderbeiträge prüfen.')
    assert w['Bewertungen']['M2'].value=='Externe Förderbeiträge prüfen.'
    assert w['Bewertungen']['E2'].value==a['reason']


def test_storage_rejects_new_review_without_question(monkeypatch):
    core.save(core.ROOT/'ai-model.json',INFO)
    r=copy.deepcopy(RECORD)
    result={'status':'Weitere Abklärung erforderlich','reason':'Test.','version':PROFILE['version'],'basis':core.basis(r),'rules':ai.RULE_VERSION,'model':INFO['name'],'model_digest':INFO['digest']}
    with pytest.raises(ValueError): core.store_assessment(r,PROFILE,result)
    assert 'assessments' not in r


@pytest.mark.parametrize('variant',['A','B','C','D','E','F','G'])
def test_variant_request_configuration_and_metrics(variant,monkeypatch):
    config=qa.variant_config(variant); seen=[]; events=[]
    legacy=variant in ('A','B','C')
    def request(method,path,**kwargs):
        if path=='version': return {'version':'test'}
        if path=='tags': return {'models':[{'name':'test:local','digest':'test','size':100}]}
        if path=='show': return {'capabilities':['completion','thinking'],'thinking':{'values':[True,False]},'details':{'quantization_level':'Q4_K_M','parameter_size':'8B'},'model_info':{'test.context_length':32768}}
        if path=='generate':
            req=kwargs['json']; seen.append(req)
            assert req['system']==config['system'] and req['format']==config['schema'] and req['think']==config['think']
            assert ('town' in json.loads(req['prompt'])['organisation'])==(variant in ('F','G'))
            return {'done':True,'response':json.dumps({'status':'Geeignet','reason':'Test.'} if legacy else {'status':'suitable','reason':'Test.','research_needed':None}), 'prompt_eval_count':123,'eval_count':10,'thinking':'NOT TO BE STORED' if config['think'] else ''}
        pytest.fail('Unexpected endpoint')
    monkeypatch.setattr(ai,'_request',request)
    result=qa.execute(qa.catalogue()[:1],['test:local'],1,events.append,variant)
    assert result['complete'] and len(seen)==1
    case=next(e for e in events if e['event']=='case')
    assert case['status']=='Geeignet' and case['generation_metrics'][0]['prompt_eval_count']==123
    assert case['generation_metrics'][0]['thinking_output_present']==config['think']
    assert 'NOT TO BE STORED' not in json.dumps(events)
    assert result['models']['test:local']['common_three_exact']==1


def test_thinking_unsupported_stops_before_inference(monkeypatch):
    def request(method,path,**kwargs):
        if path=='version': return {'version':'test'}
        if path=='tags': return {'models':[{'name':'test:local','digest':'test','size':100}]}
        if path=='show': return {'capabilities':['completion'],'thinking':{'values':[False]}}
        pytest.fail('No generation permitted')
    monkeypatch.setattr(ai,'_request',request)
    summary=qa.execute(qa.catalogue()[:1],['test:local'],1,lambda e:None,'B')
    assert summary['aborted'] and summary['written_rows']==0


def test_all_original_and_new_reference_cases_preserved():
    old=qa.expected_cases(qa.catalogue(),'A'); new=qa.expected_cases(qa.catalogue(),'F')
    assert len(old)==len(new)==80
    assert [c['record'] for c in old]==[c['record'] for c in new]
    assert sum(c['route']=='local' for c in old)==10 and sum(c['route']=='local' for c in new)==1
    assert all(c['expected'] in rules.STATUSES for c in new)
    assert len(ai.SYSTEM)<len(qa.legacy.SYSTEM)


def test_new_regional_diagnostics_are_synthetic_and_separate():
    diagnostics=qa.stress_cases()
    assert len(diagnostics)==10
    assert all(c['id'].startswith('S') for c in diagnostics)
    by_id={c['id']:c for c in diagnostics}
    assert by_id['S08']['record']['town']=='Fiktivort Nord'
    assert by_id['S08']['expected']=='Nicht geeignet'
    assert by_id['S07']['expected']=='Geeignet'
    assert len(qa.expected_cases(qa.catalogue()+diagnostics,'F'))==90


@pytest.mark.parametrize('placeholder', ['x', '???', 'xxx', 'Prüfen.', 'TODO', 'Unbekannt'])
def test_placeholder_is_not_a_research_action(placeholder):
    with pytest.raises(ai.RecordAIError):
        ai.validate(dict(status='needs_review', reason='Beitrag unklar.', research_needed=placeholder))
