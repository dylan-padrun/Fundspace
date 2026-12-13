"""Exercise native rendering order and the count gate without Streamlit or network."""
from contextlib import contextmanager
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from types import SimpleNamespace
import hashlib
import json
import sys
import pytest

TOWN = {'bfsId': 3340, 'name': 'Rapperswil-Jona', 'canton': 'SG'}
FORM = {'uid': '1', 'name': {'de': 'Stiftung'}}
PARAMS = {'towns': [TOWN], 'forms': [FORM], 'all_forms': True}
FINGERPRINT = hashlib.sha256(json.dumps(PARAMS, sort_keys=True).encode()).hexdigest()

class Rerun(Exception):
    pass

class FakeUI:
    def __init__(self):
        self.session_state = {'wizard_step': 3, 'wizard_params': PARAMS}
        self.events = []
        self.stack = []
        self.click = None
        self.choice = None
        self.value = 3

    @contextmanager
    def container(self, *, key, border):
        self.stack.append(key)
        self.events.append(('container', key, tuple(self.stack)))
        try:
            yield self
        finally:
            self.stack.pop()

    def emit(self, kind, value):
        self.events.append((kind, value, tuple(self.stack)))

    def markdown(self, value, **kw): self.emit('markdown', value)
    def caption(self, value): self.emit('caption', value)
    def write(self, value): self.emit('write', value)
    def title(self, value): self.emit('title', value)
    def header(self, value): self.emit('header', value)
    def error(self, value): self.emit('error', value)
    def info(self, value): self.emit('info', value)
    def warning(self, value): self.emit("warning", value)
    def metric(self, label, value): self.emit('metric', value)
    def columns(self, widths, **kw): return [self] * (widths if isinstance(widths, int) else len(widths))
    def button(self, label, **kw):
        self.emit('button', (label, kw.get('disabled', False)))
        return label == self.click and not kw.get('disabled', False)
    def radio(self, label, options, index):
        self.emit('radio', label)
        return self.choice or options[index]
    def number_input(self, label, **kw):
        self.emit('number', label)
        return min(self.value, kw['max_value'])
    def multiselect(self, label, options, default, **kw):
        self.emit('multiselect', label)
        return default
    @contextmanager
    def spinner(self, label): yield
    @contextmanager
    def expander(self, label, **kwargs): yield

    def empty(self):
        return self
    def rerun(self): raise Rerun()

@pytest.fixture
def wizard(monkeypatch):
    from fundspace.storage import core
    from fundspace.services import sources
    ui = FakeUI()
    monkeypatch.setitem(sys.modules, 'streamlit', ui)
    for name, values in {
        'ui_settings': {'auth': lambda: pytest.fail('Unexpected auth'), 'setup': lambda: None},
        'ui_worker': {'running': lambda: False, 'launch': lambda p: pytest.fail('Unexpected download')},
        'ui_results': {'overview': lambda *a: None},
    }.items():
        monkeypatch.setitem(sys.modules, 'fundspace.ui.' + name, SimpleNamespace(**values))
    monkeypatch.setattr(core, 'load', lambda path, default=None: {'towns': [TOWN], 'forms': [FORM]} if path.name=='catalogs.json' else default)
    monkeypatch.setattr(sources, 'count', lambda *a: pytest.fail('Unexpected count'))
    path = Path(__file__).resolve().parents[1] / 'src/fundspace/ui/ui_wizard.py'
    spec = spec_from_file_location('_sequential_wizard_test', path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, ui

def assert_hidden(ui):
    assert not any('fs_section_wizard_scope' in event[2] for event in ui.events)
    assert not any(event[:2] == ('radio', 'Downloadumfang') for event in ui.events)
    assert ('button', ('Weiter zum Downloadumfang', True)) in [e[:2] for e in ui.events]
    assert 'confirmed_params' not in ui.session_state

@pytest.mark.parametrize('preview', [None, (FINGERPRINT, 0), ('old', 50)])
def test_scope_hidden_until_valid_positive_count(wizard, preview):
    module, ui = wizard
    ui.session_state.update(preview=preview, confirmed_params={'limit': 50})
    module.render()
    assert_hidden(ui)

@pytest.mark.parametrize('mode,limit', [('Alle Registereinträge', 5), ('Benutzerdefinierte Anzahl', 3)])
def test_positive_count_then_separate_scope(wizard, mode, limit):
    module, ui = wizard
    ui.session_state['preview'] = (FINGERPRINT, 5)
    module.render()
    assert ('metric', 5) in [e[:2] for e in ui.events]
    assert not any(e[:2] == ('radio', 'Downloadumfang') for e in ui.events)
    assert ('button', ('Weiter zum Downloadumfang', False)) in [e[:2] for e in ui.events]
    ui.click = 'Weiter zum Downloadumfang'
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['wizard_step'] == 4
    ui.events.clear(); ui.click = None; ui.choice = mode
    module.render()
    containers = [e[1] for e in ui.events if e[0] == 'container']
    assert 'fs_section_wizard_scope' in containers
    assert 'fs_section_wizard_count' not in containers
    assert not any('Trefferzahl erneut ermitteln' in str(e) for e in ui.events)
    assert ui.session_state['confirmed_params']['limit'] == limit
    assert ('button', ('Weiter zur Bestätigung', False)) in [e[:2] for e in ui.events]
    ui.click = 'Weiter zur Bestätigung'
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['wizard_step'] == 5
    ui.events.clear(); ui.click=None
    module.render()
    assert not any(e[0] in ('radio','multiselect','number') for e in ui.events)
    assert not any('Ändern' == e[1][0] for e in ui.events if e[0]=='button')
    assert ('button',('Download starten',False)) in [e[:2] for e in ui.events]

@pytest.mark.parametrize('failure', [False, True])
def test_recount_clears_previous_confirmation(wizard, monkeypatch, failure):
    module, ui = wizard
    ui.session_state.update(preview=(FINGERPRINT, 5), confirmed_params={'limit': 5}, max_step=4)
    def count(*a):
        if failure: raise RuntimeError('synthetic error')
        return 0
    monkeypatch.setattr(module.sources, 'count', count)
    ui.click = 'Trefferzahl erneut ermitteln'
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['max_step'] == 3
    ui.click = None
    ui.events.clear()
    module.render()
    assert_hidden(ui)
    assert any(e[0] == ('error' if failure else 'info') for e in ui.events)

@pytest.mark.parametrize('step,control,help_title', [(1,'multiselect','Welche Standorte werden berücksichtigt?')])
def test_help_below_selection(wizard, step, control, help_title):
    module, ui = wizard
    ui.session_state.update(wizard_step=step, wizard_towns=['3340'], wizard_town_data=[TOWN])
    module.render()
    inputs = [i for i,e in enumerate(ui.events) if e[0] == control]
    help_index = next(i for i,e in enumerate(ui.events) if e[0]=='markdown' and help_title in e[1])
    assert inputs and max(inputs) < help_index
    assert not any('fs_split_' in e[1] for e in ui.events if e[0] == 'container')



def test_stepper_replaces_expander_and_preserves_state(wizard):
    module, ui = wizard
    ui.session_state.update(wizard_step=3, max_step=3, wizard_towns=['3340'],
                            wizard_town_data=[TOWN], wizard_all=True, wizard_custom_ids=[],
                            preview=(FINGERPRINT, 5))
    ui.click='Gemeinden'
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['wizard_step']==1
    assert ui.session_state['preview']==(FINGERPRINT,5)
    assert ui.session_state['wizard_towns']==['3340']
    ui.click='Trefferzahl'
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['wizard_step']==3
    assert not any('wizard_reached' in str(e) for e in ui.events)


def test_stepper_blocks_unreached_confirmation(wizard):
    module,ui=wizard
    ui.session_state.update(wizard_step=3,max_step=3)
    ui.click='Bestätigung'
    module.render()
    assert ui.session_state['wizard_step']==3
    assert ('button',('Bestätigung',True)) in [e[:2] for e in ui.events]
    assert_hidden(ui)


def test_stepper_criteria_change_relocks_future(wizard):
    module,ui=wizard
    ui.session_state.update(wizard_step=2,max_step=4,wizard_towns=['3340'],wizard_town_data=[TOWN],
                            wizard_all=True,preview=(FINGERPRINT,5),confirmed_params={'limit':3})
    ui.click='Auswahl aufheben'
    with pytest.raises(Rerun): module.render()
    ui.click=None
    module.render()
    assert ui.session_state['max_step']==2
    assert 'preview' not in ui.session_state and 'confirmed_params' not in ui.session_state
    ui.click='Bestätigung'
    ui.events.clear()
    module.render()
    assert ui.session_state['wizard_step']==2
    assert ('button',('Bestätigung',True)) in [e[:2] for e in ui.events]


@pytest.mark.parametrize('step', [4,5])
@pytest.mark.parametrize('preview', [None, (FINGERPRINT, 0), ('old', 50)])
def test_invalid_count_blocks_direct_scope_and_confirmation(wizard, step, preview):
    module,ui=wizard
    ui.session_state.update(wizard_step=step, max_step=5, preview=preview, confirmed_params={'limit':3})
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['wizard_step']==3
    assert ui.session_state['max_step']==3
    assert 'confirmed_params' not in ui.session_state


def test_confirmation_requires_current_scope(wizard):
    module,ui=wizard
    ui.session_state.update(wizard_step=5,max_step=5,preview=(FINGERPRINT,5),confirmed_params=dict(PARAMS,limit=6,estimated_total=5))
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['wizard_step']==4
    assert ui.session_state['max_step']==4


def test_successful_explicit_count_does_not_advance_automatically(wizard, monkeypatch):
    module,ui=wizard
    calls=[]
    def count(*args):
        calls.append(args); return 5
    monkeypatch.setattr(module.sources,'count',count)
    ui.click='Trefferzahl ermitteln'
    with pytest.raises(Rerun): module.render()
    assert len(calls)==1
    assert ui.session_state['wizard_step']==3
    assert ui.session_state['preview']==(FINGERPRINT,5)
    ui.click=None; module.render()
    assert len(calls)==1
    assert 'confirmed_params' not in ui.session_state


def test_provider_cooldown_does_not_disable_manual_count(wizard,monkeypatch):
    module,ui=wizard
    def count(*args): raise module.request_control.Cooldown(10**12)
    monkeypatch.setattr(module.sources,'count',count)
    ui.click='Trefferzahl ermitteln'
    with pytest.raises(Rerun): module.render()
    assert ('button',('Trefferzahl ermitteln',False)) in [e[:2] for e in ui.events]
    assert 'Registeranbieter' in ui.session_state['count_error']
    assert not any('Wartezeit aktualisieren' in str(e) for e in ui.events)


def test_confirmation_shows_job_interval(wizard):
    module,ui=wizard
    ui.session_state.update(wizard_step=5,max_step=5,preview=(FINGERPRINT,5),confirmed_params=dict(PARAMS,limit=3,estimated_total=5),wizard_request_config={'mode':'slow','custom_seconds':15})
    module.render()
    assert any(e[0]=='markdown' and 'Besonders schonend · 30 Sekunden' in e[1] for e in ui.events)
    assert ('button',('Download starten',False)) in [e[:2] for e in ui.events]


def test_count_uses_job_interval(wizard,monkeypatch):
    module,ui=wizard
    ui.choice='Standard · 5 Sekunden'; ui.click='Trefferzahl ermitteln'
    observed=[]
    def count(*args):
        observed.append(module.request_control.interval(module.request_control.CONFIG.get())); return 5
    monkeypatch.setattr(module.sources,'count',count)
    with pytest.raises(Rerun): module.render()
    assert observed==[5] and ui.session_state['wizard_request_config']['mode']=='normal'
    assert module.request_control.CONFIG.get() is None


def test_chips_default_toggle_restore_and_no_network(wizard):
    module,ui=wizard
    ui.session_state.update(wizard_step=2, max_step=2, wizard_towns=['3340'],wizard_town_data=[TOWN])
    module.render()
    assert ui.session_state['wizard_params']['forms']==[]
    assert not ui.session_state['wizard_all']
    assert ('button',('Alle auswählen',False)) in [e[:2] for e in ui.events]
    assert ('button',('Auswahl aufheben',True)) in [e[:2] for e in ui.events]
    assert ('button',('Weiter zur Trefferzahl',True)) in [e[:2] for e in ui.events]
    assert ('button',('Stiftung',False)) in [e[:2] for e in ui.events]
    assert not any(e[0] in ('radio','multiselect') for e in ui.events)
    ui.click='Stiftung'
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['wizard_params']==PARAMS
    ui.click='Auswahl aufheben'
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['wizard_params']['forms']==[]
    ui.click='Alle auswählen'
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['wizard_params']==PARAMS
    ui.click=None; ui.events.clear(); module.render()
    assert ('button',('Weiter zur Trefferzahl',False)) in [e[:2] for e in ui.events]


def test_chips_preserve_current_count_when_unchanged(wizard):
    module,ui=wizard
    ui.session_state.update(wizard_step=2,max_step=4,wizard_towns=['3340'],wizard_town_data=[TOWN],
                            wizard_all=True,preview=(FINGERPRINT,5),confirmed_params={'limit':3})
    module.render()
    assert ui.session_state['preview']==(FINGERPRINT,5)
    assert ui.session_state['max_step']==4
    assert ui.session_state['confirmed_params']=={'limit':3}


def test_chip_ids_keep_catalog_order_and_ignore_stale_ids():
    from fundspace.ui.form_selection import selected_form_ids, toggle_form_id
    options={'ag':{},'gmbh':{},'verein':{}}
    assert selected_form_ids(options,True,[])==['ag','gmbh','verein']
    assert selected_form_ids(options,False,['verein','obsolete','ag','ag'])==['ag','verein']
    assert selected_form_ids(options,False,[])==[]
    assert toggle_form_id(['ag','verein'],'ag')==['verein']
    assert toggle_form_id(['ag'],'gmbh')==['ag','gmbh']


def test_partial_chip_selection_uses_official_ids(wizard, monkeypatch):
    module,ui=wizard
    other={'uid':'2','name':{'de':'Verein'}}
    monkeypatch.setattr(module.core,'load',lambda path,default=None: {'towns':[TOWN],'forms':[FORM,other]} if path.name=='catalogs.json' else default)
    ui.session_state.update(wizard_step=2,max_step=2,wizard_towns=['3340'],wizard_town_data=[TOWN])
    ui.click='Verein'
    with pytest.raises(Rerun): module.render()
    ui.click=None; module.render()
    assert ui.session_state['wizard_params']=={'towns':[TOWN],'forms':[other],'all_forms':False}
    assert ui.session_state['wizard_custom_ids']==['2']
    ui.click='Weiter zur Trefferzahl'
    with pytest.raises(Rerun): module.render()
    ui.click='Trefferzahl ermitteln'; calls=[]
    monkeypatch.setattr(module.sources,'count',lambda towns,forms:calls.append((towns,forms)) or 5)
    with pytest.raises(Rerun): module.render()
    assert calls==[([TOWN],[other])]


def test_empty_selection_blocks_direct_count(wizard):
    module,ui=wizard
    ui.session_state.update(wizard_step=3,max_step=5,wizard_params=dict(PARAMS,forms=[],all_forms=False),preview=(FINGERPRINT,5))
    ui.click='Trefferzahl ermitteln'
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['wizard_step']==2
    assert ui.session_state['max_step']==2
    assert 'preview' not in ui.session_state


def test_new_research_after_launch_resets_form_selection(wizard,monkeypatch,tmp_path):
    module,ui=wizard
    ui.session_state.update(wizard_step=5,max_step=5,wizard_all=True,wizard_custom_ids=[],preview=(FINGERPRINT,5),confirmed_params=dict(PARAMS,limit=3,estimated_total=5))
    monkeypatch.setattr(module.core,'new_job',lambda params:tmp_path)
    monkeypatch.setattr(module,'launch',lambda path:None)
    ui.click='Download starten'
    with pytest.raises(Rerun): module.render()
    assert ui.session_state['page']=='Meine Recherchen'
    assert ui.session_state['wizard_step']==1
    assert 'wizard_all' not in ui.session_state and 'wizard_custom_ids' not in ui.session_state
    assert 'wizard_params' not in ui.session_state
    ui.session_state.update(wizard_step=2,wizard_towns=['3340'],wizard_town_data=[TOWN])
    ui.click=None; ui.events.clear(); module.render()
    assert ui.session_state['wizard_params']['forms']==[]
    assert ('button',('Weiter zur Trefferzahl',True)) in [e[:2] for e in ui.events]
