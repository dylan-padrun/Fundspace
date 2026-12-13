"""QA-runner tests: simulated responses are NOT evidence of semantic model quality."""
import importlib.util
import json
from pathlib import Path
import pytest
from fundspace.services import ai, assessment_rules as rules
from fundspace.storage import core

spec=importlib.util.spec_from_file_location('qa_ai_assessment',Path(__file__).resolve().parents[1]/'scripts/qa_ai_assessment.py')
qa=importlib.util.module_from_spec(spec); spec.loader.exec_module(qa)


def test_catalogue_all_80_and_routes():
    cases=qa.catalogue()
    assert len(cases)==80
    assert len(qa.GAPS)==10
    assert len(qa.LOCAL)==10
    for c in qa.expected_cases(cases+qa.stress_cases(),'F'):
        purpose=c['record']['purpose']; local=rules.exclusion(purpose,c['profile']['text'])
        result=local[0] if local else ('Weitere Abklärung erforderlich' if not purpose.strip() else None)
        assert (result is not None)==(c['route']=='local'),c['id']
        if result: assert result==c['expected'],c['id']
    assert sum(c['route']=='model' for c in qa.expected_cases(cases,'F'))==79


def fake(monkeypatch, answer=None, change=False, cloud=False):
    calls=[]; generated=0
    def request(method,path,**kwargs):
        nonlocal generated
        calls.append(path)
        if path=='version': return {'version':'synthetic'}
        if path=='tags': return {'models':[{'name':'test:local','digest':'new' if change and generated else 'old','size':1,**({'remote_host':'synthetic.invalid'} if cloud else {})}]}
        if path=='show': return {'capabilities':['completion']}
        if path=='generate':
            generated+=1
            assert kwargs['json']['system'].startswith(ai.SYSTEM)
            assert kwargs['json']['options']=={'temperature':0,'num_ctx':8192}
            assert kwargs['json']['model']=='test:local'
            payload=json.loads(kwargs['json']['prompt']); assert set(payload['organisation'])=={'name','form','purpose','town'}
            assert payload['organisation']['name'].startswith('Fiktive Organisation')
            return {'done':True,'response':json.dumps(answer if answer is not None else {'status':'suitable','research_needed':None,'reason':'Synthetische Testantwort.'})}
        pytest.fail('Unexpected mock endpoint')
    monkeypatch.setattr(ai,'_request',request)
    return calls


def test_full_mock_comparison_isolated_and_counts(monkeypatch):
    calls=fake(monkeypatch); events=[]; root=core.ROOT
    before=core.selected_model()
    summary=qa.execute(qa.catalogue(),['test:local'],2,events.append)
    assert summary['complete'] and summary['written_rows']==160
    assert core.ROOT==root and core.selected_model()==before
    assert calls.count('generate')==158
    stats=summary['models']['test:local']
    assert stats['baseline_local_exact']==2 and stats['baseline_model_rows']==158
    assert stats['manual_semantic_review']=='required'
    assert [v['rows'] for v in stats['stable_cases_by_repeat'].values()]==[65,65]
    assert stats['stable_category_disagreements']==[]
    assert events[0]['event']=='manifest' and len(events[0]['prompt_sha256'])==64
    assert events[-1]['event']=='summary'


def test_model_change_aborts_and_does_not_save_result(monkeypatch):
    calls=fake(monkeypatch,change=True); events=[]
    summary=qa.execute(qa.catalogue()[:2],['test:local'],1,events.append)
    assert summary['aborted'] and not summary['complete'] and calls.count('generate')==1
    row=next(e for e in events if e['event']=='case'); assert 'error' in row and 'status' not in row


def test_remote_model_rejected_before_inference(monkeypatch):
    calls=fake(monkeypatch,cloud=True); events=[]
    summary=qa.execute(qa.catalogue()[:1],['test:local'],1,events.append)
    assert summary['aborted'] and summary['written_rows']==0 and 'generate' not in calls


def test_record_failure_counts_both_attempts(monkeypatch):
    calls=fake(monkeypatch,answer={'status':'invalid','reason':'Test.'}); events=[]
    summary=qa.execute(qa.catalogue()[:1],['test:local'],1,events.append)
    assert summary['complete'] and summary['models']['test:local']['technical_failures']==1
    row=next(e for e in events if e['event']=='case'); assert row['generations']==2 and not row['exact_match']


def test_plan_never_requests_or_creates_report(tmp_path,monkeypatch):
    def fail(*a,**kw): pytest.fail('No Ollama requests permitted')
    monkeypatch.setattr(ai,'_request',fail)
    out=tmp_path/'plan.jsonl'
    assert qa.main(['--model','test:local','--output',str(out)])==0 and not out.exists()


def test_existing_output_not_overwritten(tmp_path,monkeypatch):
    def fail(*a,**kw): pytest.fail('No Ollama requests permitted')
    monkeypatch.setattr(ai,'_request',fail)
    out=tmp_path/'existing.jsonl'; out.write_text('original')
    with pytest.raises(FileExistsError): qa.main(['--run','--model','test:local','--output',str(out)])
    assert out.read_text()=='original'


def test_adversarial_semantic_gap_is_documented_not_fixed():
    response={'status':'suitable','research_needed':None,'reason':'Der Betrieb hat bereits 10’000 Franken gespendet.'}
    assert ai.validate(response)=={**response,'status':'Geeignet'}  # existing AI-01 limit, not a semantic pass
