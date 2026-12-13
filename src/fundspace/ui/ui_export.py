"""One visible download action; locally cache exactly one consistent XLSX snapshot."""
import hashlib
import json
from datetime import datetime
from fundspace.storage import core
from fundspace.ui.ui_messages import explain


def snapshot_key(p, snapshot, profile=None, *, model=None):
    # Include parameters and all exported state, not just record count or journal seq.
    identity = [core.RULE_VERSION, model if model is not None else (core.active_model() if profile else None), str(p), core.parameters(p), snapshot,
                {k: profile.get(k) for k in ('id','name','version','text')} if profile else None]
    return hashlib.sha256(json.dumps(identity, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def prepare(p, snapshot, profile, cache, *, model=None, prepared_rows=None):
    if profile and model is None:
        model = core.active_model()
    key = snapshot_key(p, snapshot, profile, model=model)
    previous = cache.get('fs_export_snapshot')
    if previous and previous[0] == key:
        return previous
    # Only replace on success; never offer older bytes if generation failed.
    result = (key, core.export(p, profile, snapshot=snapshot, model=model, prepared_rows=prepared_rows), core.now())
    cache['fs_export_snapshot'] = result
    return result


def render(p, snapshot, profile=None, *, key):
    import streamlit as st
    try:
        model = core.active_model() if profile else None
        rows = core.rows(snapshot, profile, model=model)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        st.error('Die lokalen Bewertungsdaten konnten nicht gelesen werden. Bitte prüfe die Einstellungen und die Sicherung.'); return
    try:
        with st.spinner('Excel-Datei wird vorbereitet …'):
            prepared = prepare(p, snapshot, profile, st.session_state, model=model, prepared_rows=rows)
    except Exception as exc:
        st.error(explain(exc, 'export'))
    else:
        st.download_button('Excel herunterladen', prepared[1], 'organisationen.xlsx',
                           'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                           type='primary', key=f'{key}_export_{p.name}')
        st.caption(f'Datei: {len(rows)} Organisationen · Stand {datetime.fromisoformat(prepared[2]).astimezone().strftime("%d.%m.%Y %H:%M:%S")}. '+
                   ('Bewertungen für das gewählte Vereinsprofil.' if profile else 'Registerliste ohne profilbezogene Bewertungen.'))
    if rows:
        search = st.text_input('Organisation suchen', key=f'{key}_search_{p.name}')
        visible = [r for r in rows if search.casefold() in str(r[0]).casefold()]
        st.caption(f'{len(visible)} von {len(rows)} Organisationen. Excel enthält den gesamten gespeicherten Stand.')
        st.dataframe([dict(zip(core.HEADERS,r)) for r in visible],use_container_width=True,hide_index=True)
    else:
        st.info('Noch keine Organisationen gespeichert.')
