from fundspace.design.wizard_layout import stepper_items, criteria, COUNT_TEXT, LIMIT_TEXT, COVERAGE_TEXT, ZEFIX_TEXT

def test_stepper_current_and_complete():
    for step in range(1,6):
        items=list(stepper_items(step, step))
        assert sum(item[2]=='current' for item in items)==1
        assert sum(item[2]=='done' for item in items)==step-1
        assert sum(item[2]=='future' for item in items)==5-step
        assert [item[0] for item in items if not item[4]]==list(range(1,step))


def test_previously_reached_forward_steps():
    items=list(stepper_items(2,3))
    assert [(i,status,disabled) for i,_,status,_,disabled in items]==[(1,'done',False),(2,'current',True),(3,'reached',False),(4,'future',True),(5,'future',True)]

def test_criteria_and_data_transparency():
    params={'towns':[{'name':'Jona'}],'forms':[{'uid':1,'name':{'de':'Stiftung'}}],'all_forms':False}
    assert criteria(params)==('Jona','Stiftung')
    assert criteria(dict(params,all_forms=True))==('Jona','Alle Rechtsformen')
    assert 'unterschiedlichen Registerkennungen' in COUNT_TEXT
    assert 'keine Detaildaten' in COUNT_TEXT
    assert 'Erst nach deiner Bestätigung' in ZEFIX_TEXT
    assert 'nicht die garantierte Anzahl' in LIMIT_TEXT
    assert 'nicht vollständig live geprüft' in COVERAGE_TEXT


def test_vertical_wizard_keeps_navigation_separate_from_content(monkeypatch):
    import sys
    from contextlib import contextmanager
    from types import SimpleNamespace
    from fundspace.design.wizard_layout import wizard_body
    stack, buttons, captions, calls = [], [], [], []
    @contextmanager
    def container(*, key, border):
        stack.append(key)
        try: yield
        finally: stack.pop()
    def columns(widths, **kw):
        assert widths == [1, 2.7]
        return [SimpleNamespace(container=container)] * 2
    def button(label, **kw):
        buttons.append((label, kw, tuple(stack)))
        return False
    def caption(value): captions.append((value,tuple(stack)))
    monkeypatch.setitem(sys.modules,'streamlit',SimpleNamespace(container=container,columns=columns,button=button,caption=caption))
    with wizard_body(2,3,calls.append):
        assert stack == ['fs_vertical_wizard','fs_wizard_content']
    assert not stack and not calls
    assert len(buttons)==5
    assert all('fs_group_stepper' in path and 'fs_wizard_content' not in path for _,_,path in buttons)
    assert [kw['disabled'] for _,kw,_ in buttons] == [False,True,False,True,True]
    assert ('Schritt 2 von 5',('fs_vertical_wizard','fs_wizard_content','fs_step_progress')) in captions

