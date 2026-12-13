from fundspace.design.visual_system import panel_title, help_box, scope_status, NAVY, BLUE, SLATE, WHITE, BACKGROUND, HELP_BACKGROUND, LIGHT_TEXT, TEXT, MUTED, CSS

def luminance(color):
    channels=[int(color[i:i+2],16)/255 for i in (1,3,5)]
    channels=[c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4 for c in channels]
    return sum(c*w for c,w in zip(channels,(.2126,.7152,.0722)))

def ratio(a,b):
    x,y=sorted((luminance(a),luminance(b)))
    return (y+.05)/(x+.05)

def test_palette_contrast():
    for foreground,background in [(WHITE,NAVY),(WHITE,BLUE),(WHITE,SLATE),(TEXT,BACKGROUND),(BLUE,HELP_BACKGROUND),(BLUE,WHITE),(LIGHT_TEXT,NAVY),(TEXT,WHITE),(MUTED,WHITE),(NAVY,HELP_BACKGROUND),('#64748B',WHITE),(LIGHT_TEXT,'#334155')]:
        assert ratio(foreground,background)>=4.5

def test_scope_state():
    assert scope_status(None,'a')==('active','pending')
    assert scope_status(('a',0),'a')==('active','pending')
    assert scope_status(('b',10),'a')==('active','pending')
    assert scope_status(('a',10),'a')==('done','active')

def test_markup_escapes_and_names_status():
    assert '&lt;script&gt;' in panel_title('<script>')
    assert 'Noch nicht verfügbar' in panel_title('Download','pending')
    assert 'Aktueller Arbeitsbereich' in panel_title('Treffer','active')
    assert 'Abgeschlossen' in panel_title('Treffer','done')
    assert 'fundspace-help' in help_box('LINDAS','Test',True)
    assert 'https://lindas.admin.ch/' in help_box('LINDAS','Test',True)
    assert '&lt;b&gt;' in help_box('<b>','Test')


def test_workspace_surface_and_spacing_tokens():
    assert BACKGROUND == '#F1F5F9' and NAVY == '#16243A' and WHITE == '#FFFFFF'
    assert '--fs-pad:32px' in CSS and '--fs-group-gap:32px' in CSS
    assert '--fs-section-gap:32px' in CSS and 'line-height:1.6' in CSS
    assert 'st-key-fs_shell' in CSS and 'st-key-fs_wizard_nav' in CSS
    assert 'Aktueller Arbeitsbereich' not in panel_title('Gemeinden','active',show_active_status=False)
    assert 'Abgeschlossen' in panel_title('Treffer','done',show_active_status=False)


def test_native_section_nesting(monkeypatch):
    import sys
    from contextlib import contextmanager
    from types import SimpleNamespace
    from fundspace.design.visual_system import workspace, section, content_card, heading, group
    stack=[]; events=[]
    @contextmanager
    def container(*, key, border):
        assert border is False
        stack.append(key); events.append(('container',tuple(stack)))
        try: yield
        finally: stack.pop()
    def markdown(value, **kwargs):
        events.append(('markdown',tuple(stack)))
        assert kwargs.get('unsafe_allow_html') is True
    def text(value): events.append(('text',tuple(stack)))
    monkeypatch.setitem(sys.modules,'streamlit',SimpleNamespace(container=container, markdown=markdown, title=text, caption=text))
    with workspace():
        heading('test','Title','Description')
        with section('test','Title','active'):
            with group('input'): text('Native input placeholder')
        with content_card('other'): text('Native table placeholder')
    assert ('markdown',('fs_shell','fs_section_test')) in events
    assert ('text',('fs_shell','fs_section_test','fs_body_test','fs_group_input')) in events
    assert ('text',('fs_shell','fs_card_other')) in events
    assert not stack


def test_fluid_shell_and_responsive_split():
    assert 'max-width:960px' not in CSS
    assert 'max-width:none !important;width:100%' in CSS
    assert 'clamp(24px,2.5vw,48px)' in CSS
    assert 'container-type:inline-size' in CSS
    assert '@container fs-workspace (max-width: 860px)' in CSS
    assert 'flex:1 1 100%' in CSS
    assert 'st-key-fs_split_' in CSS
    assert 'margin-left:auto;width:auto' in CSS
    assert 'background:var(--fs-page)' in CSS


def test_top_navigation_style_and_semantics():
    from fundspace.ui.ui_sidebar import MAIN_PAGES, RESEARCH_PAGES, status_markup, target_page
    assert MAIN_PAGES == ('Recherche','KI-Bewertungen','Vereinsprofile','Einstellungen')
    assert RESEARCH_PAGES == ('Neue Recherche','Meine Recherchen')
    assert target_page('Recherche','Meine Recherchen') == 'Meine Recherchen'
    assert target_page('Recherche','invalid') == 'Neue Recherche'
    assert 'Zefix-Zugang hinterlegt' in status_markup(True)
    assert 'Verbindung nicht aktuell geprüft' in status_markup(True)
    assert 'Zefix noch nicht eingerichtet' in status_markup(False)
    assert 'configured' not in status_markup(False)
    assert 'Version 0.9.22' in status_markup(True)
    assert 'fs_topnav' in CSS and 'fs_footer' in CSS
    assert 'button:focus-visible' in CSS
    for fg,bg in [(LIGHT_TEXT,NAVY), (WHITE,BLUE), (WHITE,'#334155'),('#4ADE80',NAVY)]:
        assert ratio(fg,bg)>=4.5


def test_appwide_contrast_and_bold_titles():
    from fundspace.design import branding, visual_system as vs, wizard_layout as wl
    for foreground, background in [(vs.NAVY,vs.WHITE),(vs.MUTED,vs.HELP_BACKGROUND),(vs.WHITE,vs.BLUE),(vs.WHITE,'#1D4ED8'),(vs.LIGHT_TEXT,vs.NAVY)]:
        assert ratio(foreground,background)>=4.5
    for foreground, background in [(vs.CONTROL_BORDER,vs.WHITE),(vs.CONTROL_BORDER,vs.HELP_BACKGROUND),(vs.FOCUS,vs.WHITE),(vs.SIDEBAR_FOCUS,vs.NAVY)]:
        assert ratio(foreground,background)>=3
    assert 'font-size:24px;font-weight:700' in branding.CSS
    assert 'font-size:var(--fs-card-title-size);font-weight:700' in vs.CSS
    assert ':is(h1,h2,h3,h4,h5,h6) {font-weight:700' in vs.CSS
    assert 'st-key-fs_vertical_wizard' in wl.CSS
    assert '@container fs-workspace (max-width: 850px)' in wl.CSS
    assert 'min-height:104px' in vs.CSS and 'min-height:80px' in vs.CSS
    for fg,bg in [(vs.NAVY,'#E8F0FE'),(vs.MUTED,'#E8F0FE'),(vs.MUTED,vs.BACKGROUND)]:
        assert ratio(fg,bg)>=4.5


def test_compact_classic_navigation_contract():
    from fundspace.design import branding
    assert 'Intelligente Geldgebersuche' not in branding.WORDMARK
    assert 'fundspace-tagline' not in branding.CSS
    topnav = [line for line in CSS.splitlines() if 'st-key-fs_topnav' in line]
    assert not any('margin-left:auto' in line or 'stColumn' in line for line in topnav)
    assert any('gap:16px !important' in line and 'justify-content:flex-start' in line for line in topnav)
    assert any('border-bottom-color:#60A5FA' in line and '[kind="primary"]' in line for line in topnav)
    assert any('background:transparent !important' in line for line in topnav)
    for foreground, background in [('#93C5FD', NAVY),('#93C5FD','#283B53'),(WHITE,'#283B53'),(NAVY,'#D1E5FA'),(NAVY,'#EAF1F8'),(NAVY,'#DCE8F4')]:
        assert ratio(foreground,background)>=4.5
    assert ratio('#60A5FA',NAVY)>=3


def test_classic_tabs_native_navigation(monkeypatch):
    import sys
    from contextlib import contextmanager
    from types import SimpleNamespace
    from fundspace.ui import ui_sidebar
    state={}
    stack=[]; buttons=[]; marks=[]
    clicked=set()
    class Rerun(Exception): pass
    @contextmanager
    def container(key, border):
        stack.append(key)
        try: yield
        finally: stack.pop()
    def button(label, **kwargs):
        buttons.append((stack[-1], label, kwargs['type'], kwargs['key']))
        return kwargs['key'] in clicked
    def rerun(): raise Rerun()
    def markdown(value, **kwargs): marks.append((stack[-1],value))
    monkeypatch.setitem(sys.modules,'streamlit', SimpleNamespace(session_state=state,container=container,button=button,markdown=markdown,rerun=rerun))
    import pytest
    for page in ('Neue Recherche','Meine Recherchen','KI-Bewertungen','Vereinsprofile','Einstellungen'):
        buttons.clear(); marks.clear(); state['page']=page
        assert ui_sidebar.render()==page
        top=[b for b in buttons if b[0]=='fs_topnav']
        assert tuple(b[1] for b in top)==ui_sidebar.MAIN_PAGES
        assert [b[1] for b in top if b[2]=='primary']==['Recherche' if page in ui_sidebar.RESEARCH_PAGES else page]
        assert len(marks)==1 and 'Intelligente Geldgebersuche' not in marks[0][1]
        sub=[b for b in buttons if b[0]=='fs_subnav']
        assert [b[1] for b in sub if b[2]=='primary']==([page] if page in ui_sidebar.RESEARCH_PAGES else [])
    state['page']='Meine Recherchen'; clicked.add('fs_nav_KI-Bewertungen')
    with pytest.raises(Rerun): ui_sidebar.render()
    assert state['page']=='KI-Bewertungen'
    clicked.clear(); clicked.add('fs_nav_Recherche')
    with pytest.raises(Rerun): ui_sidebar.render()
    assert state['page']=='Meine Recherchen'
