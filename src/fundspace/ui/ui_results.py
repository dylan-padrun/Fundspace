import streamlit as st
from fundspace.design.visual_system import section, content_card, heading
from fundspace.storage import core
from fundspace.ui import research_view
from datetime import datetime, timezone
import time, math
from fundspace.services import request_control
from fundspace.ui.ui_worker import running, launch, worker_state
from fundspace.ui.ui_messages import explain
from fundspace.ui import ui_manual, ui_export

@st.fragment(run_every=2)
def overview(p):
    if p in worker_state().get('storage_errors', ()):
        st.error('Der Download wurde unterbrochen. Der Arbeitsstand konnte nicht gelesen oder gespeichert werden. Bitte prüfe Speicherplatz, Schreibrechte und Sicherung.')
    try:
        s=core.state(p)
        params=core.parameters(p)
        if not isinstance(params,dict): raise ValueError('Ungültige Rechercheparameter.')
    except (ValueError,OSError,TypeError,KeyError,AttributeError,core.sqlite3.Error):
        st.error('Der lokale Arbeitsstand ist beschädigt. Bitte die Sicherung prüfen. Es werden keine Daten überschrieben.'); return
    w=worker_state(); active=running() and w['job']==p
    status=research_view.effective_status(s,active)
    finished = status in ('Abgeschlossen', 'Downloadlimit erreicht')
    manual = bool(params.get('manual'))
    show_results = not active and (finished or manual)
    view_section = (section('results_list', 'Organisationen und Excel-Export') if show_results
                    else section('results_progress', 'Recherchefortschritt'))
    with view_section:
        if show_results:
            label = 'Manuelle Liste' if manual else status
            st.caption(f"{label} · Gespeicherte Organisationen: {len(s['records'])}")
        else:
            st.metric('Gespeicherte Organisationen',len(s['records']))
            st.write('Status: '+status)
        limit=params.get('limit')
        if limit and not show_results:
            st.progress(min(1.0,s.get('processed',0)/limit),text=f"{s.get('processed',0)} von maximal {limit} Registereinträgen verarbeitet")
        if status=='Downloadlimit erreicht': st.caption('Der gewählte Downloadumfang wurde verarbeitet. Die Liste enthält nicht zwingend alle passenden Registereinträge.')
        if status=='Abgeschlossen': st.caption('Auftrag abgeschlossen. Die Registerabdeckung ist nicht vollständig verifiziert.')
        counters=s.get('counters',{})
        missing_purpose=sum(1 for r in s['records'].values() if not r.get('purpose'))
        if missing_purpose: st.caption(f'{missing_purpose} gespeicherte Organisationen ohne Zweckangabe. Diese Information ist nicht verfügbar oder noch zu ergänzen.')
        if s.get('journal_warning'): st.warning(s['journal_warning'])
        if s.get('error') and not active:
            # Old versions could store upstream text. Only show the new controlled vocabulary.
            from fundspace.services.importer import safe_error
            st.warning(safe_error(s['error']))
        if active:
            view=request_control.snapshot()
            st.caption(f"Abrufgeschwindigkeit: {request_control.MODES[view['mode']][0]} · {view['seconds']} Sekunden")
            if view['phase'] in ('waiting','backoff'):
                left=max(0,math.ceil(view['until']-time.time()))
                if left:
                    st.markdown('**'+('Wartezeit nach Verbindungsfehler' if view['phase']=='backoff' else 'Wartezeit zwischen Anfragen')+'**')
                    st.write(f'Nächste Anfrage frühestens in {left//60:02d}:{left%60:02d}.')
            elif view['phase']=='request': st.markdown('**Registerdaten werden abgerufen**')
            else: st.caption('Lokale Daten werden verarbeitet.')
            if st.button('Pausieren',key='pause'+p.name): w['stop'].set(); st.info('Die Recherche pausiert. Eine bereits laufende Anfrage wird zuerst abgeschlossen.')
        elif status in ('Konfiguriert','Unterbrochen','Pausiert') and not params.get('manual'):
            try:
                cfg=request_control.validated(params.get('request_config',request_control.DEFAULT))
            except ValueError:
                cfg=None; st.warning('Die gespeicherte Abrufgeschwindigkeit ist ungültig. Bitte prüfe die Sicherung.')
            if cfg is not None: st.caption(f"Abrufgeschwindigkeit: {request_control.MODES[cfg['mode']][0]} · {request_control.interval(cfg)} Sekunden")
            if limit is None: st.warning('Dieser ältere Auftrag hat kein Downloadlimit. Bitte bereite eine neue Recherche vor.')
            elif st.button('Recherche fortsetzen',key='resume'+p.name,disabled=running() or cfg is None):
                try: launch(p)
                except Exception as e: st.error(explain(e,'start'))
        if show_results:
            ui_export.render(p, dict(s,status=status), key='research')
        if counters:
            with st.expander('Abrufdetails', expanded=False):
                st.caption(f"Lokal wiederverwendet: {counters.get('reused',0)} · Nicht passend: {counters.get('not_matching',0)} · Nicht mehr verfügbar: {counters.get('missing',0)} · Zu prüfen: {counters.get('review',0)}")
    if not show_results:
        with section('results_list', 'Organisationen und Excel-Export'):
            st.caption('Teilstand · Die Liste zeigt die bisher gespeicherten Organisationen.')
            ui_export.render(p, dict(s,status=status), key='research')


def job_label(j):
    try: return research_view.label(core.parameters(j.parent),core.state(j.parent),core.job_created(j.parent))
    except (ValueError,OSError,TypeError,KeyError,AttributeError,core.sqlite3.Error): return 'Beschädigter Arbeitsstand – Sicherung prüfen ('+j.parent.name[:8]+')'

def _rows():
    active = worker_state()['job'] if running() else None
    for path, params, created, status, count in core.research_summaries():
        try:
            title, date = research_view.title_and_date(params, created)
            status = ('Manuelle Liste' if params.get('manual') else
                      research_view.effective_status({'status': status}, path == active))
        except (TypeError, AttributeError, KeyError):
            st.error('Eine Recherche ist beschädigt. Bitte prüfe die Sicherung.')
            continue
        yield path, title, date, status, count


def _list():
    with content_card('results_selection'):
        if st.button('Neue Recherche', key='results_new', type='primary'):
            st.session_state['page'] = 'Neue Recherche'
            st.rerun()
        rows = list(_rows())
        if not rows:
            if not core.jobs():
                st.info('Du hast noch keine Recherche gespeichert.')
            return
        filters = st.session_state.get('research_filters', ('', 'Alle Status'))
        search, selector = st.columns([2, 1])
        st.session_state.setdefault('research_search', filters[0])
        query = search.text_input('Recherche suchen', placeholder='Gemeinde oder Datum',
                                  key='research_search')
        options = ['Alle Status'] + sorted({row[3] for row in rows})
        current_filter = st.session_state.get('research_status', filters[1])
        st.session_state['research_status'] = current_filter if current_filter in options else options[0]
        status = selector.selectbox('Status', options, key='research_status')
        st.session_state['research_filters'] = query, status
        matches = [row for row in rows if (status == options[0] or status == row[3])
                   and query.strip().casefold() in f'{row[1]} {row[2]}'.casefold()]
        if not matches:
            st.info('Keine passende Recherche. Ändere den Suchbegriff oder den Statusfilter.')
        for path, title, date, current, count in matches:
            st.divider()
            name, total, progress, action = st.columns([4, 2, 2, 1.5], vertical_alignment='center')
            name.text(title)
            name.caption(date)
            total.metric('Gespeicherte Organisationen', count)
            progress.text(current)
            if action.button('Öffnen', key='open_research_'+path.name):
                st.session_state['selected_job'] = str(path)
                st.session_state['research_detail'] = str(path)
                st.rerun()


@st.fragment(run_every=2)
def _live_list():
    if not running():
        st.rerun()
    _list()


def render():
    heading('results', 'Meine Recherchen')
    detail = st.session_state.get('research_detail')
    if not detail:
        if running():
            _live_list()
        else:
            _list()
        return
    job = next((j for j in core.jobs() if str(j.parent) == detail), None)
    if job is None:
        st.session_state.pop('research_detail', None)
        st.warning('Die gewählte Recherche ist nicht mehr verfügbar.')
        _list()
        return
    with content_card('results_selection'):
        if st.button('Zurück zur Übersicht', key='results_back', icon=':material/arrow_back:'):
            st.session_state.pop('research_detail', None)
            st.rerun()
        p = job.parent
        try:
            title, date = research_view.title_and_date(core.parameters(p), core.job_created(p))
        except (ValueError, OSError, TypeError, KeyError, AttributeError, core.sqlite3.Error):
            st.error('Die Recherche konnte nicht gelesen werden. Bitte prüfe die Sicherung.')
            return
        st.text(f'{title} · {date}')
    overview(p)
    try: core.state(p)
    except (ValueError,OSError,TypeError,KeyError,AttributeError,core.sqlite3.Error): return
    with content_card('results_actions'):
        if running():
            st.info('Während eines Downloads sind manuelle Änderungen nicht verfügbar.'); return
        ui_manual.render(p)
