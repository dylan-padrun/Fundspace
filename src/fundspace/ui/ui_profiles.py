import hashlib
import uuid

import streamlit as st

from fundspace.design.visual_system import heading, section
from fundspace.services import ai
from fundspace.storage import core
from fundspace.ui.ui_messages import explain


def _open(profile=None):
    # Keep the original snapshot until save so a concurrent edit cannot be lost.
    st.session_state['profile_editor'] = (uuid.uuid4().hex, profile)


def _editor(token, original):
    editing = original is not None
    title = 'Vereinsprofil bearbeiten' if editing else 'Vereinsprofil anlegen'
    with section('profile_edit', title, status='active', show_active_status=False):
        if editing:
            st.warning('Wenn du das PDF durch eine andere Version ersetzt, gelten die bisherigen '
                       'Bewertungen als veraltet. Sie bleiben im Verlauf erhalten.')
        with st.form(f'profile_{token}', border=False):
            name = st.text_input('Vereinsname', value=original['name'] if editing else '',
                                 key=f'profile_name_{token}')
            pdf = st.file_uploader('Neues PDF mit auswählbarem Text' if editing else 'PDF mit auswählbarem Text',
                                   type=['pdf'], key=f'profile_pdf_{token}')
            st.caption('Die PDF-Datei bleibt lokal. Erst wenn du eine Bewertung mit OpenAI startest, '
                       'wird der ausgelesene Text an OpenAI übermittelt.')
            with st.container(horizontal=True):
                save = st.form_submit_button('Änderungen speichern' if editing else 'Vereinsprofil speichern',
                                             type='primary')
                cancel = st.form_submit_button('Abbrechen')
        if cancel:
            del st.session_state['profile_editor']
            st.rerun()
        if not save:
            return
        if not name.strip() or pdf is None:
            st.error('Gib einen Vereinsnamen ein und wähle ein PDF mit lesbarem Text aus.')
            return
        try:
            with st.spinner('PDF wird gelesen und das Vereinsprofil gespeichert …'):
                data = pdf.getvalue()
                profile = dict(id=original['id'] if editing else uuid.uuid4().hex,
                               name=name.strip(), version=hashlib.sha256(data).hexdigest(),
                               text=ai.pdf_text(data))
                core.save_profile_pdf(profile, data, expected=original)
        except Exception as exc:
            st.error(explain(exc, 'profile'))
            return
        del st.session_state['profile_editor']
        st.session_state['profile_saved'] = True
        st.rerun()


def render():
    heading('profiles', 'Meine Vereinsprofile',
            'Hinterlege ein Vereinsdossier für die KI-Bewertung. Für die Recherche ist kein Profil nötig.')
    if 'profile_editor' in st.session_state:
        _editor(*st.session_state['profile_editor'])
        return
    profiles = core.profiles()
    if st.session_state.pop('profile_saved', False):
        st.success('Vereinsprofil gespeichert.')
    st.button('Vereinsprofil anlegen', type='primary', on_click=_open)
    for index, saved in enumerate(profiles.values()):
        with section(f'profile_{index}', saved['name']):
            text = saved.get('text') or ''
            if text.strip():
                st.caption('PDF-Text vorhanden')
                with st.expander('PDF-Text anzeigen'):
                    with st.container(height=260):
                        st.text(text)
            else:
                st.warning('Kein lesbarer Text vorhanden. Hinterlege ein neues PDF.')
            st.button('Profil bearbeiten', key=f'edit_profile_{saved["id"]}',
                      on_click=_open, args=(saved,))
