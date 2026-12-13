"""Horizontal navigation; status describes configuration, not a live check."""
from fundspace.design import branding
from fundspace.storage import core

RESEARCH_PAGES = ('Neue Recherche', 'Meine Recherchen')
MAIN_PAGES = ('Recherche', 'KI-Bewertungen', 'Vereinsprofile', 'Einstellungen')


def target_page(label, last_research='Neue Recherche'):
    if label == 'Recherche':
        return last_research if last_research in RESEARCH_PAGES else RESEARCH_PAGES[0]
    if label in MAIN_PAGES or label in RESEARCH_PAGES:
        return label
    return RESEARCH_PAGES[0]


def status_markup(configured, checked=None):
    label = 'Zefix-Zugang hinterlegt' if configured else 'Zefix noch nicht eingerichtet'
    dot = ' configured' if configured else ''
    note = '<div>Verbindung nicht aktuell geprüft</div>' if configured else ''
    if configured and checked and checked.get('date'):
        from datetime import datetime
        try:
            date=datetime.fromisoformat(checked['date']).astimezone().strftime('%d.%m.%Y %H:%M')
            note='<div>Letzte Prüfung: '+('erfolgreich' if checked.get('ok') else 'fehlgeschlagen')+' · '+date+'</div>'
        except (ValueError,TypeError): pass
    return (f'<div class="fundspace-nav-heading">SYSTEMSTATUS</div>'
            f'<div class="fs-status"><span aria-hidden="true" class="fs-status-dot{dot}"></span>{label}{note}</div>'
            '<div class="fs-status fs-status-local">Lokale Datenspeicherung</div>'
            f'<div class="fs-footer-version">Version {branding.VERSION}</div>')


def render():
    import streamlit as st
    page = target_page(st.session_state.setdefault('page', 'Neue Recherche'))
    if page in RESEARCH_PAGES:
        st.session_state['fs_last_research'] = page
    def switch(label):
        target=target_page(label, st.session_state.get('fs_last_research'))
        if target=='Einstellungen' and page!=target:
            st.session_state.pop('fs_local_models',None)
        st.session_state['page'] = target
        st.rerun()
    with st.container(key='fs_topnav', border=False):
        st.markdown(branding.WORDMARK, unsafe_allow_html=True)
        for label, ico, active in (('Recherche','search',page in RESEARCH_PAGES),
                                   ('KI-Bewertungen','psychology',page=='KI-Bewertungen'),
                                   ('Vereinsprofile','groups',page=='Vereinsprofile'),
                                   ('Einstellungen','settings',page=='Einstellungen')):
            if st.button(label,key='fs_nav_'+label,icon=f':material/{ico}:',type='primary' if active else 'secondary',use_container_width=False):
                switch(label)
    if page in RESEARCH_PAGES:
        with st.container(key='fs_subnav', border=False):
            for label in RESEARCH_PAGES:
                if st.button(label,key='fs_subnav_'+label,type='primary' if page==label else 'secondary'):
                    switch(label)
    return page


def render_footer():
    import streamlit as st
    with st.container(key='fs_footer', border=False):
        configured = bool(core.load(core.ROOT/'catalogs.json', {}) and core.load(core.ROOT/'settings.json', {}).get('user'))
        st.markdown('<div class="fs-status-row">'+status_markup(configured,core.load(core.ROOT/'connection-status.json',{}))+'</div>',unsafe_allow_html=True)
