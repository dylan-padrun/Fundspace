"""Regression tests for durable incremental writes and current release contracts."""
import io
import json
import re
from pathlib import Path
import pytest
from openpyxl import load_workbook
from fundspace.storage import core, journal
from fundspace.services import ai, assessment_rules
from test_ai_quality import make_batch, mock_generate, PROFILE, INFO


def test_incremental_batch_replays_only_at_start(tmp_path, monkeypatch):
    p,s,keys=make_batch(tmp_path,monkeypatch)
    mock_generate(monkeypatch)
    original=journal.read; reads=[]
    def read(path):
        reads.append(path)
        return original(path)
    monkeypatch.setattr(journal,'read',read)
    assert ai.run_batch(p,s,keys,PROFILE,INFO)==0
    assert len(reads)==2  # full validation + journal preparation, not per record
    assert all(core.assessment(r,PROFILE)['status']=='Geeignet' for r in core.state(p)['records'].values())


def test_stale_incremental_write_never_overwrites(tmp_path, monkeypatch):
    p,s,keys=make_batch(tmp_path,monkeypatch)
    stale=core.state(p)
    mock_generate(monkeypatch)
    ai.run_batch(p,s,[keys[0]],PROFILE,INFO)
    before=(p/'records.jsonl').read_bytes()
    with pytest.raises(ValueError,match='gleichzeitig'):
        core.persist(p,stale,keys[1])
    with pytest.raises(ValueError,match='gleichzeitig'):
        ai.run_batch(p,stale,[keys[1]],PROFILE,INFO)
    assert (p/'records.jsonl').read_bytes()==before


def test_durable_assessment_replayed_after_checkpoint_failure(tmp_path, monkeypatch):
    p,s,keys=make_batch(tmp_path,monkeypatch)
    mock_generate(monkeypatch)
    original=core._checkpoint
    def fail_after_append(path,snapshot):
        if snapshot['_seq']>1: raise OSError('synthetic checkpoint failure')
        return original(path,snapshot)
    monkeypatch.setattr(core,'_checkpoint',fail_after_append)
    progress=[]
    with pytest.raises(OSError): ai.run_batch(p,s,keys,PROFILE,INFO,lambda i,n:progress.append(i))
    fresh=core.state(p)
    assert not progress and fresh['_seq']==2
    assert core.assessment(fresh['records'][keys[0]],PROFILE)['status']=='Geeignet'
    assert all(core.assessment(fresh['records'][k],PROFILE)['status']=='Nicht bewertet' for k in keys[1:])


def test_partial_tail_not_extended_by_incremental_write(tmp_path, monkeypatch):
    p,s,keys=make_batch(tmp_path,monkeypatch)
    path=p/'records.jsonl'
    with path.open('ab') as f: f.write(b'{"seq":2')
    before=path.read_bytes()
    with pytest.raises(ValueError,match='unvollständigen'):
        core.persist(p,s,keys[0])
    assert path.read_bytes()==before
    recovered=core.state(p); assert recovered['journal_warning']
    mock_generate(monkeypatch)
    ai.run_batch(p,recovered,keys,PROFILE,INFO)
    assert list(p.glob('journal-tail-*.bak'))
    assert len(core.state(p)['records'])==3


def test_missing_journal_does_not_overwrite_checkpoint(tmp_path, monkeypatch):
    p,s,keys=make_batch(tmp_path,monkeypatch)
    (p/'records.jsonl').unlink()
    before=(p/'state.json').read_bytes()
    with pytest.raises(ValueError): core.persist(p,s)
    with pytest.raises(ValueError): core.state(p)
    assert (p/'state.json').read_bytes()==before


@pytest.mark.parametrize('bad_records',[None,[],{'bad':None}])
def test_invalid_legacy_records_fail_closed(tmp_path,monkeypatch,bad_records):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    p=core.new_job({}); core.save(p/'state.json',{'status':'Konfiguriert','records':bad_records})
    with pytest.raises(ValueError): core.state(p)


def test_legacy_batch_migrates_without_losing_other_records(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    p=core.new_job({'manual':True})
    for name in ('A','B','C'): core.manual(p,name,'AG','Test','Kultur','Test')
    s=core.state(p); keys=list(s['records']); mock_generate(monkeypatch)
    assert not (p/'records.jsonl').exists()
    ai.run_batch(p,s,keys[:1],PROFILE,INFO)
    fresh=core.state(p)
    assert len(fresh['records'])==3 and fresh['_seq']==2
    assert core.assessment(fresh['records'][keys[0]],PROFILE)['status']=='Geeignet'
    assert core.assessment(fresh['records'][keys[1]],PROFILE)['status']=='Nicht bewertet'


def test_export_linear_rows_and_formula_protection(tmp_path,monkeypatch):
    p,s,keys=make_batch(tmp_path,monkeypatch)
    s['records'][keys[0]]['name']='=SUM(1,2)'; core.persist(p,s)
    mock_generate(monkeypatch); ai.run_batch(p,s,keys,PROFILE,INFO)
    w=load_workbook(io.BytesIO(core.export(p,PROFILE)))
    assert w['Ergebnisse'].max_row==4 and w['Ergebnisse'].max_column==6
    assert w['Bewertungen'].max_row==4 and w['Bewertungen'].sheet_state=='hidden'
    name=next(c for c in w['Ergebnisse']['A'] if c.value=='=SUM(1,2)')
    assert name.data_type=='s'
    assert w['Informationen'].sheet_state=='visible'


def test_reference_catalogue_and_deterministic_subset(monkeypatch):
    text=Path('tests/fixtures/assessment/42_Reference_Catalogue_v0.9.22-rc.2.md').read_text(encoding='utf8')
    cases=re.findall(r'^\| (R\d{2}) \| (.*?) \| (.*?) \|',text,re.M)
    assert [c[0] for c in cases]==[f'R{i:02}' for i in range(1,81)]
    assert all(c[2] in assessment_rules.STATUSES for c in cases)
    def fail(*a,**k): pytest.fail('deterministic case must not call the model')
    monkeypatch.setattr(ai,'_request',fail)
    assert ai.evaluate({'name':'R71','purpose':'','form':'Verein'},PROFILE,info=INFO)['status']=='Weitere Abklärung erforderlich'


def test_direct_streamlit_config_loopback():
    import tomllib
    conf=tomllib.loads(Path('.streamlit/config.toml').read_text())
    assert conf['server']['address']=='127.0.0.1'
    assert conf['browser']['gatherUsageStats'] is False
