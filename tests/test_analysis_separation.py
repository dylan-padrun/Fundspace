"""Offline regression tests for selection gates, profile separation and one-click export."""
import io
from pathlib import Path
from openpyxl import load_workbook
from fundspace.storage import core
from fundspace.ui import assessment_view as view, ui_export
from fundspace.design import sizing
import pytest

P={'id':'p','name':'Testverein','version':'v1'}
Q={'id':'q','name':'Anderer Verein','version':'v1'}


def assessment(r, profile, status, **kwargs):
    return dict(version=profile['version'],basis=core.basis(r),rules=core.RULE_VERSION,status=status,research_needed='Förderung klären.' if status=='Weitere Abklärung erforderlich' else None,**kwargs)


def test_profile_specific_scopes_and_counts():
    records={k:{'name':k} for k in ('suitable','excluded','review','stale','failed','open')}
    for k,status in [('suitable','Geeignet'),('excluded','Nicht geeignet'),('review','Weitere Abklärung erforderlich'),('stale','Geeignet')]:
        r=records[k]; core.store_assessment(r,P,assessment(r,P,status))
    records['stale']['assessments']['p']['version']='old'
    core.store_assessment_failure(records['failed'],P,'Testfehler')
    s={'records':records}
    assert view.keys(s,P,view.MODES[0])==list(records)
    assert view.keys(s,P,view.MODES[1])==['open']
    assert view.keys(s,P,view.MODES[2])==['stale']
    assert view.keys(s,P,view.MODES[3])==['failed']
    assert view.keys(s,Q,view.MODES[3])==[]
    assert view.counts(s,P)==dict(suitable=1,excluded=1,review=1,stale=1,failed=1,unrated=1)
    assert view.counts(s,Q)['unrated']==6
    with pytest.raises(ValueError): view.keys(s,P,'wrong')


def test_cached_export_is_snapshot_and_profile_specific(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    p=core.new_job({'manual':True}); core.manual(p,'Test','Verein','Jona','Kultur','Quelle')
    s=core.state(p); r=next(iter(s['records'].values()))
    core.store_assessment(r,P,assessment(r,P,'Geeignet',reason='Test.'))
    cache={}; original=core.export; calls=[]
    def export(*args,**kw): calls.append(1); return original(*args,**kw)
    monkeypatch.setattr(core,'export',export)
    a=ui_export.prepare(p,s,P,cache); assert ui_export.prepare(p,s,P,cache) is a and len(calls)==1
    assert load_workbook(io.BytesIO(a[1]))['Ergebnisse']['E2'].value=='Geeignet'
    b=ui_export.prepare(p,s,None,cache); assert len(calls)==2
    wb=load_workbook(io.BytesIO(b[1])); assert wb['Ergebnisse']['E2'].value=='Nicht bewertet' and 'Bewertungen' not in wb.sheetnames
    c=ui_export.prepare(p,s,Q,cache); assert len(calls)==3
    assert load_workbook(io.BytesIO(c[1]))['Ergebnisse']['E2'].value=='Nicht bewertet'
    s['records'][next(iter(s['records']))]['name']='Changed'
    d=ui_export.prepare(p,s,Q,cache); assert len(calls)==4
    assert load_workbook(io.BytesIO(d[1]))['Ergebnisse']['A2'].value=='Changed'
    assert len(cache)==1


def test_export_failure_never_returns_previous_bytes(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    p=core.new_job({'manual':True}); s=core.state(p); cache={}
    ui_export.prepare(p,s,None,cache)
    s['status']='Pausiert'
    def fail(*a,**kw): raise OSError('test')
    monkeypatch.setattr(core,'export',fail)
    with pytest.raises(OSError): ui_export.prepare(p,s,None,cache)


def test_routes_and_shared_layout():
    ui=Path('src/fundspace/ui')
    results=(ui/'ui_results.py').read_text(); analysis=(ui/'ui_assessment.py').read_text()
    assert 'ai.run_batch' not in results and 'ui_export.render' in results
    assert 'Excel erstellen' not in results
    assert 'ai.run_batch' in analysis and 'ui_export.render' in analysis
    assert 'sources.' not in analysis and 'launch(' not in analysis
    assert sizing.page_width('KI-Bewertungen')=='wide'
    assert "page=='KI-Bewertungen': ui_assessment.render()" in Path('src/fundspace/app.py').read_text()


def test_render_results_and_manual_start_offline(tmp_path, monkeypatch):
    import sys
    from importlib.util import spec_from_file_location, module_from_spec
    from types import SimpleNamespace
    from threading import Lock

    from fundspace import ui as package
    from fundspace.services import ai, sources
    from test_sequential_wizard import FakeUI, Rerun

    class AnalysisUI(FakeUI):
        def __init__(self):
            super().__init__(); self.session_state={}; self.selection={}; self.click=None
        def selectbox(self,label,options,index,**kw):
            self.emit('selectbox',label); return self.selection.get(kw['key'],options[index])
        def radio(self,label,options,index,**kw):
            return super().radio(label,options,index)
        def button(self,label,**kw):
            self.emit('button',(kw.get('key',label),kw.get('disabled',False)))
            clicked = self.click == kw.get('key', label) and not kw.get('disabled', False)
            if clicked and kw.get('on_click'):
                kw['on_click']()
            return clicked
        def __enter__(self): return self
        def __exit__(self,*a): pass
        def progress(self,*args,**kw): return self
        def success(self,value): self.emit('success',value)
        def warning(self,value): self.emit('warning',value)
        def download_button(self,label,*a,**kw): self.emit('download',label)
        def text_input(self,*a,**kw): return ''
        def dataframe(self,*a,**kw): pass

    fake=AnalysisUI(); monkeypatch.setitem(sys.modules,'streamlit',fake)
    monkeypatch.setattr(core,'ROOT',tmp_path)
    p=core.new_job({'manual':True}); core.manual(p,'Test','Verein','Jona','Kultur','Quelle')
    core.save(tmp_path/'profiles.json', {'p':dict(P, text='Kultur'), 'q':dict(Q, text='Sport')})
    worker={'lock':Lock(),'job':None}; active=[False]
    stub=SimpleNamespace(running=lambda:active[0],worker_state=lambda:worker)
    resultstub=SimpleNamespace(job_label=lambda j:'Testrecherche')
    monkeypatch.setitem(sys.modules,'fundspace.ui.ui_worker',stub)
    monkeypatch.setitem(sys.modules,'fundspace.ui.ui_results',resultstub)
    monkeypatch.setattr(package,'ui_results',resultstub,raising=False)
    monkeypatch.setattr(sources,'count',lambda *a:pytest.fail('No register query permitted'))
    calls=[]
    monkeypatch.setattr(ai,'model_info',lambda: calls.append('model') or {})
    def batch(path,s,keys,profile,info,progress):
        calls.append(('batch',path,profile['id'],len(keys)))
        for k in keys:
            r=s['records'][k]; core.store_assessment(r,profile,assessment(r,profile,'Geeignet',reason='Test.'))
        core.persist(path,s); progress(len(keys),len(keys)); return 0
    monkeypatch.setattr(ai,'run_batch',batch)
    spec=spec_from_file_location('_analysis_render_test',Path('src/fundspace/ui/ui_assessment.py'))
    module=module_from_spec(spec); spec.loader.exec_module(module)
    def render(click=None):
        fake.click=click; fake.events.clear()
        try: module.render()
        except Rerun: pass
    render()
    assert not any(e[0] == 'download' for e in fake.events)
    fake.selection.update(analysis_choose_job=str(p), analysis_choose_profile='q')
    render()
    assert calls == []
    assert any(e[:2] == ('download', 'Excel herunterladen') for e in fake.events)
    active[0] = True
    render('analysis_start')
    assert calls == []
    active[0] = False
    render('analysis_start')
    assert calls == []
    render()
    assert calls == ['model', ('batch', p, 'q', 1)]
    render()
    assert calls == ['model', ('batch', p, 'q', 1)]
    assert ('button', ('analysis_start', True)) in [e[:2] for e in fake.events]
    record = next(iter(core.state(p)['records'].values()))
    assert set(record['assessments']) == {'q'}

    # A changed selection cancels an already queued start.
    fake.selection['analysis_choose_profile'] = 'p'
    render()
    render('analysis_start')
    fake.selection['analysis_choose_profile'] = 'q'
    render()
    assert calls == ['model', ('batch', p, 'q', 1)]

    fake.selection['analysis_choose_profile'] = 'p'
    render('analysis_start')
    core.manual(p, 'Neuer Eintrag', 'Verein', 'Jona', 'Kultur', 'Synthetisch')
    render()
    render()
    assert calls == ['model', ('batch', p, 'q', 1)]
    assert any(e[0] == 'error' and 'Bewertungsdaten wurden geändert' in e[1] for e in fake.events)

    render('analysis_start')
    def unavailable():
        calls.append('unavailable')
        raise ai.AIError('Test: Modell fehlt')
    monkeypatch.setattr(ai, 'model_info', unavailable)
    render()
    render()
    assert any(e[:2] == ('error', 'Test: Modell fehlt') for e in fake.events)
    assert calls.count('unavailable') == 1


def test_export_reads_one_model_even_if_another_session_switches(monkeypatch):
    p = core.new_job({'manual': True})
    s = core.state(p)
    for i in range(30):
        r = {'name': str(i)}
        r['assessments'] = {'p': assessment(r, P, 'Geeignet', reason='Test.')}
        s['records'][str(i)] = r
    original = core.selected_model
    calls = []

    def switch():
        model = original()
        calls.append(model)
        core.save_model_selection(dict(model, digest='replacement'))
        return model

    monkeypatch.setattr(core, 'selected_model', switch)
    cache = {}
    for status in ('Geeignet', 'Bewertung veraltet'):
        data = ui_export.prepare(p, s, P, cache)[1]
        book = load_workbook(io.BytesIO(data))
        for sheet, col in [('Ergebnisse', 5), ('Bewertungen', 4)]:
            assert {row[col-1].value for row in book[sheet].iter_rows(min_row=2)} == {status}
    assert len(calls) == 2


@pytest.mark.parametrize('size', [1000, 10000, 50000])
def test_model_reads_are_constant_for_large_lists(monkeypatch, size):
    record = {'name': 'Test'}
    record['assessments'] = {'p': assessment(record, P, 'Geeignet', reason='Test.')}
    record['assessment_history'] = {'p': [dict(record['assessments']['p'], rules='old')]}
    snapshot = {'records': dict.fromkeys(range(size), record)}
    reads = []
    original = core.selected_model

    def counted():
        reads.append(1)
        return original()

    monkeypatch.setattr(core, 'selected_model', counted)
    assert len(core.rows(snapshot, P)) == size
    assert view.counts(snapshot, P)['suitable'] == size
    assert not view.keys(snapshot, P, view.MODES[2])
    assert len(reads) == 3
