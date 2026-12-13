"""Sizing contract checks; these do not replace computed browser layout tests."""
from fundspace.design import sizing, branding, visual_system, wizard_layout


def test_central_dimensions_and_widget_rules():
    assert sizing.SIDEBAR_WIDTH == 280
    assert sizing.FORM_MAX == 1600
    for token in ('--fs-title-size:36px', '--fs-body-size:17px', '--fs-help-size:15px',
                  '--fs-control-height:52px', '--fs-icon-size:20px', '--fs-step-size:44px'):
        assert token in branding.CSS
    assert 'min-height:var(--fs-control-height)' in visual_system.CSS
    assert 'st-key-fs_vertical_wizard' in wizard_layout.CSS
    assert 'font-size:var(--fs-step-label);font-weight:700' in wizard_layout.CSS


def test_width_policy_and_native_containers(monkeypatch):
    import sys
    from types import SimpleNamespace
    assert sizing.page_width('Meine Recherchen') == 'wide'
    for page in ('Neue Recherche', 'Vereinsprofile', 'Einstellungen'):
        assert sizing.page_width(page) == 'form'
    monkeypatch.setitem(sys.modules, 'streamlit', SimpleNamespace(container=lambda **kw: kw))
    assert visual_system.page_layout('Neue Recherche') == dict(key='fs_page_form', border=False)
    assert visual_system.page_layout('Meine Recherchen') == dict(key='fs_page_wide', border=False)
    assert 'max-width:var(--fs-form-max)' in visual_system.CSS
    assert 'margin-inline:auto' in visual_system.CSS
    assert '.st-key-fs_page_wide {width:100%;max-width:none' in visual_system.CSS


def test_footer_and_responsive_rules():
    css = visual_system.CSS
    assert 'min-height:100dvh' in css and 'margin-top:auto' in css
    assert 'fs_footer' in css and 'flex-wrap:wrap' in css
    assert '@container fs-workspace (max-width: 860px)' in css
    assert '@media(max-width:700px)' in css


def test_expanded_stepper_and_responsive_sizes():
    for token in ('--fs-step-number:18px', '--fs-step-label:18px', '--fs-step-status:14px', '--fs-step-progress:16px'):
        assert token in sizing.CSS
    assert 'box-sizing:border-box' in wizard_layout.CSS
    assert 'width:var(--fs-step-size);height:var(--fs-step-size)' in wizard_layout.CSS
    assert '@container fs-workspace (max-width: 850px)' in wizard_layout.CSS
    assert 'flex:1 1 100% !important' in wizard_layout.CSS


def test_top_navigation_and_chip_spacing_contract():
    from pathlib import Path
    for rule in ('st-key-fs_topnav','st-key-fs_subnav','st-key-fs_footer','st-key-fs_form_chips','border-radius:999px'):
        assert rule in visual_system.CSS
    source=Path('src/fundspace/ui/ui_sidebar.py').read_text(encoding='utf-8')
    assert "key='fs_topnav'" in source and 'with st.sidebar' not in source
