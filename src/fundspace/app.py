from fundspace.platform_support import require_windows

require_windows()

import streamlit as st
from fundspace.storage import core
from fundspace.design import branding
from fundspace.design import visual_system, wizard_layout
from fundspace.ui import ui_settings
from fundspace.ui import ui_profiles
from fundspace.ui import ui_wizard
from fundspace.ui import ui_results, ui_sidebar, ui_assessment

st.set_page_config(page_title=branding.PRODUCT_NAME,layout='wide',initial_sidebar_state='collapsed')
st.markdown("<style>"+branding.local_font_css()+branding.CSS+visual_system.CSS+wizard_layout.CSS+"</style>", unsafe_allow_html=True)
from fundspace.storage.migration import _verify_active
try:
    # Launcher performs the full check. Also check once per new Streamlit session.
    first_check = st.session_state.get('_verified_root') != str(core.ROOT)
    _verify_active(core.ROOT, full=first_check)
    st.session_state['_verified_root'] = str(core.ROOT)
except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error):
    st.error('Die lokale SQLite-Datenbank ist nicht bereit. Bitte Fundspace über das Startskript öffnen oder die Sicherung prüfen. Es werden keine alten Dateien überschrieben.')
    st.stop()
page=ui_sidebar.render()

with visual_system.workspace():
    with visual_system.page_layout(page):
        try:
            if page=='Einstellungen': ui_settings.settings()
            elif page=='Vereinsprofile': ui_profiles.render()
            elif page=='Neue Recherche': ui_wizard.render()
            elif page=='KI-Bewertungen': ui_assessment.render()
            else: ui_results.render()
        except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error):
            # Do not expose local file contents, credentials or tracebacks in the UI.
            st.error('Die lokalen Daten oder Einstellungen konnten nicht verarbeitet werden. Bitte prüfe die Sicherung. Es erfolgt keine automatische Wiederaufnahme.')

try:
    ui_sidebar.render_footer()
except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error):
    st.warning('Der lokale Systemstatus konnte nicht gelesen werden. Bitte prüfe die Einstellungen.')
