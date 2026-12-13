"""Single-page assessment workflow for saved research and club profiles."""
import streamlit as st
from fundspace.design.visual_system import heading, section
from fundspace.storage import core
from fundspace.services import ai, openai_api
from fundspace.ui import assessment_view as view, ui_export, ui_results, research_view
from fundspace.ui.ui_worker import running, worker_state
from fundspace.ui.ui_messages import explain


def _preview(snapshot, keys, text):
    fields = ai.openai_preview((snapshot['records'][key] for key in keys), text)
    if not fields:
        st.info('Für diese Auswahl werden keine Organisationsdaten oder PDF-Texte an OpenAI gesendet.')
        return
    st.caption(f'Bis zu {len(fields)} kostenpflichtige API-Anfragen. OpenAI erhält pro Anfrage '
               'den PDF-Text und die Angaben zu einer Organisation.')
    if len(fields) < len(keys):
        st.caption(f'Ohne Übermittlung an OpenAI in diesem Lauf: {len(keys) - len(fields)}.')
    with st.expander('Daten für OpenAI prüfen'):
        st.markdown('**Text aus dem Vereins-PDF**')
        with st.container(height=220):
            st.text(text)
        st.markdown('**Organisationen**')
        with st.container(height=260):
            for number, row in enumerate(fields, 1):
                if number > 1:
                    st.divider()
                st.text(f"{number}. {row['name']}\nRechtsform: {row['form']}\n"
                        f"Ort: {row['town']}\nZweck: {row['purpose']}")


def render():
    heading('analysis', 'KI-Bewertungen')
    state = st.session_state
    draft = state.setdefault('fs_analysis_draft', {})
    jobs = {str(job.parent): job for job in core.jobs()}
    profiles = core.profiles()
    if not jobs:
        st.info('Speichere zuerst eine Recherche unter «Neue Recherche».')
        return
    if not profiles:
        st.info('Lege zuerst unter «Vereinsprofile» ein Profil mit einem lesbaren PDF an.')
        return
    try:
        model = core.active_model()
    except (OSError, ValueError, TypeError):
        st.error('KI-Anbieter oder Modellauswahl beschädigt. Bitte Einstellungen prüfen.')
        return

    with section('analysis_selection', 'Bewertung vorbereiten'):
        job_options = [''] + list(jobs)
        previous_job = draft.get('job', state.get('selected_job', ''))
        profile_options = [''] + list(profiles)
        previous_profile = draft.get('profile')
        research_column, profile_column = st.columns(2)
        with research_column:
            job = st.selectbox(
                'Gespeicherte Recherche', job_options,
                index=job_options.index(previous_job) if previous_job in jobs else 0,
                format_func=lambda key: ui_results.job_label(jobs[key]) if key else 'Recherche auswählen',
                key='analysis_choose_job',
            )
        with profile_column:
            profile_id = st.selectbox(
                'Vereinsprofil', profile_options,
                index=profile_options.index(previous_profile) if previous_profile in profiles else 0,
                format_func=lambda key: profiles[key]['name'] if key else 'Verein auswählen',
                key='analysis_choose_profile',
            )
        previous_mode = draft.get('mode')
        mode = st.radio(
            'Bewertungsumfang', view.MODES,
            index=view.MODES.index(previous_mode) if previous_mode in view.MODES else 1,
            key='analysis_mode',
        )
        profile = profiles.get(profile_id)
        draft.update(job=job, profile=profile_id, version=profile['version'] if profile else None,
                     mode=mode, model=model)
        selection = view.selection(draft)
        # Previous wizard receipts must not be replayed by the single-page workflow.
        run = state.get('fs_analysis_page_run')
        if run and run['selection'] != selection:
            state.pop('fs_analysis_page_run')
            run = None
        if not job or profile is None:
            st.caption('Wähle eine Recherche und ein Vereinsprofil, um Bewertungen zu sehen oder zu starten.')
            return
        p = jobs[job].parent
        try:
            snapshot = core.state(p)
        except (ValueError, OSError, TypeError, KeyError, AttributeError, core.sqlite3.Error):
            state.pop('fs_analysis_page_run', None)
            st.error('Der lokale Arbeitsstand ist beschädigt. Bitte prüfe die Sicherung oder wähle eine andere Recherche.')
            return

    with section('analysis_run', 'Bewertung starten', status='active', show_active_status=False):
        cloud = model.get('provider') == 'openai'
        candidates = view.keys(snapshot, profile, mode)
        keys = candidates[:openai_api.MAX_RECORDS] if cloud else candidates
        provider = 'OpenAI · externe Verarbeitung' if cloud else 'Ollama · lokale Verarbeitung'
        st.markdown(f'**{len(keys)} von {len(snapshot["records"])} Organisationen für diesen Lauf**')
        st.caption(f'{provider} · {model["name"]}')
        if len(candidates) > len(keys):
            st.info(f'{len(candidates)} Organisationen entsprechen deiner Auswahl. OpenAI verarbeitet höchstens '
                    f'{openai_api.MAX_RECORDS} pro Lauf.' +
                    (' Wähle «Nur unbewertete Organisationen», um die nächsten zu bewerten.'
                     if mode == view.MODES[0] else ''))
        ready = bool(keys)
        if ready:
            try:
                ai.validate_profile_text(profile.get('text'))
            except ai.AIError as exc:
                st.error(str(exc))
                ready = False
        else:
            st.info('Für diese Auswahl gibt es nichts zu bewerten. Die vorhandenen Ergebnisse findest du unten.')
        if cloud and ready:
            _preview(snapshot, keys, profile['text'])
            st.warning('Verwende für Bewertungen mit OpenAI kein Vereins-PDF mit sensiblen Daten. '
                       'Je nach OpenAI-Einstellungen können die übermittelten Daten für das Modelltraining verwendet werden.')
        if running():
            st.info('Bitte warte, bis der laufende Download beendet oder pausiert ist.')
        if run and run['status'] == 'running':
            run.update(status='finished', ok=False,
                       message='Bewertung unterbrochen. Bereits gespeicherte Ergebnisse bleiben erhalten.')
        pending = run is not None and run['status'] == 'pending'
        if ready and not pending:
            request = dict(selection=selection, status='pending', keys=keys, processed=0,
                           revision=snapshot['_revision'], profile_text_hash=core.profile_text_hash(profile['text']))

            def queue():
                state['fs_analysis_page_run'] = request

            st.button('Mit OpenAI bewerten' if cloud else 'Bewertung starten', key='analysis_start',
                      type='primary', disabled=running() or ai.MODEL_LOCK.locked(), on_click=queue)
        else:
            st.button('Mit OpenAI bewerten' if cloud else 'Bewertung starten', key='analysis_start',
                      type='primary', disabled=True)
        if pending:
            execute(p, profile, draft, run)
            st.rerun()
        if run and run.get('message'):
            (st.success if run.get('ok') else st.error)(run['message'])

    with section('analysis_export', 'Bewertungsergebnisse'):
        show_summary(snapshot, profile)
        active = running() and worker_state()['job'] == p
        snapshot = dict(snapshot, status=research_view.effective_status(snapshot, active))
        ui_export.render(p, snapshot, profile, key='analysis')


def execute(p,profile,draft,run):
    # Consume the explicit start before any external call. Subsequent renders only show the outcome.
    run['status']='running'
    keys=run['keys']
    progress=st.progress(0,text=f'0 von {len(keys)} Organisationen verarbeitet')
    try:
        with ai.MODEL_LOCK, worker_state()['lock']:
            if running(): raise ai.AIError('Bitte beende oder pausiere zuerst den Download.')
            current=core.profiles().get(profile['id'])
            if not current or current['version']!=profile['version']:
                raise ai.AIError('Das Vereinsprofil wurde geändert. Wähle es erneut.')
            snapshot=core.state(p)
            cloud = draft.get('model', {}).get('provider') == 'openai'
            text = current.get('text')
            ai.validate_profile_text(text)
            if (run['profile_text_hash'] != core.profile_text_hash(text)
                    or run['revision'] != snapshot['_revision']):
                raise ai.AIError('Die Bewertungsdaten wurden geändert. Bitte starte mit der aktuellen Auswahl erneut.')
            candidates = view.keys(snapshot, current, draft['mode'])
            if cloud:
                candidates = candidates[:openai_api.MAX_RECORDS]
            if candidates != keys:
                raise ai.AIError('Der Umfang hat sich geändert. Bitte bestätige die aktualisierte Auswahl erneut.')
            if draft.get('model')!=core.active_model():
                raise ai.AIError('Die Modellauswahl wurde geändert. Bitte bestätige die Bewertung erneut.')
            info = draft['model'] if cloud else ai.model_info()
            if keys: progress.progress(0,text=f'0 von {len(keys)} verarbeitet · {snapshot["records"][keys[0]].get("name","")}')
            def update(i,total):
                run['processed']=i
                next_name=f' · {snapshot["records"][keys[i]].get("name","")}' if i<total else ''
                progress.progress(i/total,text=f'{i} von {total} Organisationen verarbeitet{next_name}')
            try:
                failed = ai.run_batch(p, snapshot, keys, current, info, update)
            finally:
                # First use pins the default model, even if a later record fails.
                selected = draft['model']
                if (not cloud and selected['digest'] is None and info.get('digest')
                        and selected['name'] == info['name'] and core.selected_model() == info):
                    draft['model'] = info.copy()
                    run['selection'] = view.selection(draft)
            run.update(ok=not failed,processed=len(keys),message=f'{len(keys)-failed} Bewertungen gespeichert; {failed} nicht erfolgreich.' if failed else 'Bewertungen gespeichert.')
    except Exception as exc:
        run.update(ok=False,message=str(exc) if isinstance(exc,ai.AIError) else explain(exc,'assessment'))
    run['status']='finished'


def show_summary(snapshot, profile):
    counts=view.counts(snapshot,profile)
    st.markdown('**Fachliche Einschätzung**')
    cols=st.columns(3)
    for i,(label,key) in enumerate([('Geeignet','suitable'),('Weitere Abklärung erforderlich','review'),('Nicht geeignet','excluded')]):
        cols[i].metric(label,counts[key])
    st.markdown('**Bearbeitungsstatus**')
    cols=st.columns(3)
    for i,(label,key) in enumerate([('Nicht bewertet','unrated'),('Bewertung veraltet','stale'),('Bewertung fehlgeschlagen','failed')]):
        cols[i].metric(label,counts[key])
