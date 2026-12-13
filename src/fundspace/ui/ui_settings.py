import streamlit as st
from fundspace.design.visual_system import heading
from fundspace.storage import core
from fundspace.services import sources
from fundspace.ui.ui_messages import explain
from fundspace import platform_support as platform

def auth():
    user=core.load(core.ROOT/'settings.json',{}).get('user','')
    return user,platform.get_password(user)
def check_connection(credentials=None, refresh=False):
    # Persist only status and timestamp; no username/password or error payload.
    try:
        towns,forms=sources.catalogs(auth() if credentials is None else credentials)
        if refresh: core.save(core.ROOT/'catalogs.json',{'towns':towns,'forms':forms,'date':core.now()})
    except Exception:
        core.save(core.ROOT/'connection-status.json',{'ok':False,'date':core.now()}); raise
    core.save(core.ROOT/'connection-status.json',{'ok':True,'date':core.now()})


def setup():
    st.subheader('Zefix-Verbindung einrichten')
    st.write(f'Zefix ist der zentrale Firmenindex der Schweiz. Mit deinem Zugang lädt Fundspace die amtlichen Gemeinde- und Rechtsformlisten. Dein Passwort wird sicher in {platform.credential_label()} gespeichert.')
    with st.form('credentials',clear_on_submit=True):
        user=st.text_input('Zefix-Benutzername',value=core.load(core.ROOT/'settings.json',{}).get('user','')); pw=st.text_input('Zefix-Passwort',type='password')
        if st.form_submit_button('Verbinden und Auswahllisten laden',type='primary'):
            try:
                if not user.strip() or not pw: raise ValueError('Bitte Benutzername und Passwort eingeben.')
                backend=platform.credential_backend()
                with st.spinner('Verbindung wird geprüft ...'):
                    towns,forms=sources.catalogs((user,pw))
                    if not towns or not forms or any('bfsId' not in t or 'name' not in t or 'canton' not in t for t in towns) or any('uid' not in f for f in forms): raise ValueError('Amtliche Kataloge haben ein unerwartetes Format.')
                    platform.set_password(user,pw,backend)
                    core.save(core.ROOT/'settings.json',{'user':user}); core.save(core.ROOT/'catalogs.json',{'towns':towns,'forms':forms,'date':core.now()}); core.save(core.ROOT/'connection-status.json',{'ok':True,'date':core.now()})
                st.rerun()
            except Exception as e:
                code=getattr(getattr(e,'response',None),'status_code',None)
                st.error(explain(e, 'connection'))


def settings():
    heading('settings', 'Einstellungen')
    user=core.load(core.ROOT/'settings.json',{}).get('user')
    configured=bool(user and core.load(core.ROOT/'catalogs.json',{}))
    with st.expander('Zefix-Zugang', expanded=False):
        if configured:
            st.write('Zugang hinterlegt')
            from datetime import datetime
            checked=core.load(core.ROOT/'connection-status.json',{})
            st.caption(('Letzte Prüfung: '+('erfolgreich' if checked.get('ok') else 'fehlgeschlagen')+' · '+datetime.fromisoformat(checked['date']).astimezone().strftime('%d.%m.%Y %H:%M')) if checked.get('date') else 'Die aktuelle Verbindung wurde noch nicht geprüft.')
            cat=core.load(core.ROOT/'catalogs.json',{})
            if cat.get('date'): st.caption('Auswahllisten geladen: '+datetime.fromisoformat(cat['date']).astimezone().strftime('%d.%m.%Y %H:%M'))
            if st.button('Verbindung prüfen'):
                try:
                    # Explicit small catalog requests only.
                    with st.spinner('Zefix-Verbindung wird geprüft …'):
                        check_connection()
                    st.success('Zefix ist erreichbar.')
                except Exception as e: st.error(explain(e,'connection'))
            if st.button('Amtliche Auswahllisten aktualisieren'):
                try:
                    with st.spinner('Amtliche Auswahllisten werden geladen …'):
                        check_connection(refresh=True)
                    for key in ('wizard_towns','wizard_town_data','wizard_params','wizard_all','wizard_custom_ids','confirmed_params','preview','count_error','max_step','wizard_request_config'):
                        st.session_state.pop(key,None)
                    st.session_state['wizard_step']=1
                    st.success('Auswahllisten aktualisiert. Neue Recherchen beginnen mit der aktuellen Auswahl.')
                except Exception as e: st.error(explain(e,'connection'))
            if st.toggle('Zugang ändern', key='settings_change_zefix'):
                setup()
        else: setup()
    ai_settings()
    with st.expander('Lokale Daten', expanded=False):
        st.caption('Lokaler Datenordner')
        st.code(str(core.ROOT),language=None)
        st.caption(f'Das Passwort liegt in {platform.credential_label()}, der Benutzername in den lokalen Einstellungen.')


def ai_settings():
    from fundspace.services import ai
    labels = {'ollama': 'Ollama (lokal)', 'openai': 'OpenAI API'}
    provider = core.ai_provider()
    with st.expander('KI-Anbieter · ' + labels[provider], expanded=False):
        with st.form('ai_provider_form'):
            chosen = st.radio('Anbieter auswählen', list(labels), index=list(labels).index(provider),
                              format_func=labels.get)
            if st.form_submit_button('Anbieter speichern', disabled=ai.MODEL_LOCK.locked()):
                if ai.MODEL_LOCK.acquire(blocking=False):
                    try:
                        core.save_ai_provider(chosen)
                    finally:
                        ai.MODEL_LOCK.release()
                    st.rerun()
                st.warning('Warte, bis die laufende Bewertung beendet ist.')
    if provider == 'openai':
        openai_settings()
    else:
        local_ai_settings()


def openai_settings():
    from fundspace.services import ai, openai_api
    with st.expander('OpenAI-Verbindung', expanded=False):
        st.write('Modell: GPT-5.4 mini')
        st.caption('Die Nutzung wird über dein OpenAI-API-Projekt abgerechnet. '
                   'Erstelle dort einen [API-Schlüssel](https://platform.openai.com/api-keys).')
        with st.form('openai_key_form', clear_on_submit=True):
            key = st.text_input('OpenAI-API-Schlüssel', type='password')
            save = st.form_submit_button('Schlüssel speichern', disabled=ai.MODEL_LOCK.locked())
        if save:
            change_openai_key(platform.save_openai_key, 'API-Schlüssel im System-Schlüsselbund gespeichert.', key)
        if st.button('Schlüssel entfernen', disabled=ai.MODEL_LOCK.locked()):
            change_openai_key(platform.remove_openai_key, 'API-Schlüssel aus Fundspace entfernt.')
        try:
            key_saved = platform.openai_key_saved()
            st.caption('API-Schlüssel gespeichert.' if key_saved else 'Kein API-Schlüssel gespeichert.')
        except platform.CredentialError:
            key_saved = False
            st.caption('Der gespeicherte API-Schlüssel konnte nicht geprüft werden.')
        if not key_saved:
            st.session_state.pop('fs_openai_access_check', None)
        if st.button('Modellzugriff prüfen', disabled=not key_saved or ai.MODEL_LOCK.locked()):
            try:
                with st.spinner('Modellzugriff bei OpenAI wird geprüft …'):
                    openai_api.check_connection()
            except (ai.AIError, platform.CredentialError) as exc:
                st.session_state['fs_openai_access_check'] = (False, str(exc))
            else:
                st.session_state['fs_openai_access_check'] = (True, 'Das API-Projekt hat Zugriff auf das Modell.')
        check = st.session_state.get('fs_openai_access_check')
        if check is None:
            st.caption('Modellzugriff in dieser Sitzung noch nicht geprüft.')
        else:
            ok, message = check
            (st.success if ok else st.error)(f'Letzte Prüfung in dieser Sitzung: {message}')
        st.caption('Die Zugriffsprüfung sendet keine Bewertungsdaten. Sie prüft den Modellzugriff. '
                   'Ob dein Projekt Anfragen abrechnen kann, zeigt sich beim Start einer Bewertung.')


def change_openai_key(action, success_message, *args):
    from fundspace.services import ai
    if not ai.MODEL_LOCK.acquire(blocking=False):
        st.warning('Warte, bis die laufende Bewertung beendet ist.')
        return
    try:
        action(*args)
    except platform.CredentialError as exc:
        st.error(str(exc))
    else:
        st.session_state.pop('fs_openai_access_check', None)
        st.success(success_message)
    finally:
        ai.MODEL_LOCK.release()


def local_ai_settings():
    from fundspace.services import ai
    with st.expander('Lokale KI', expanded=False):
        st.write('Ollama führt KI-Modelle auf deinem Computer aus. Fundspace benötigt es nur für die freiwillige Förderbewertung.')
        try: active=core.selected_model()
        except (OSError,ValueError,TypeError):
            st.error('Die lokale Modellauswahl ist beschädigt. Bitte Sicherung prüfen.'); return
        state=st.session_state
        refresh=st.button('Modellliste aktualisieren',key='ai_refresh')
        if refresh or 'fs_local_models' not in state:
            try:
                with st.spinner('Lokale Modelle werden gesucht …'):
                    state['fs_local_models']=ai.available_models()
                state.pop('fs_local_model_error',None)
            except ai.AIError as exc:
                state['fs_local_models']=[]; state['fs_local_model_error']=str(exc)
            state.pop('ai_choose_model',None)
        models=state['fs_local_models']
        st.markdown('**Aktuell verwendetes Modell: '+active['name']+'**')
        if state.get('fs_local_model_error'): st.warning(state['fs_local_model_error']); return
        st.caption(f'Ollama verfügbar · {len(models)} geeignete lokale Modelle')
        if not models:
            st.warning('Keine geeigneten lokalen Textmodelle gefunden. Installiere ein Modell in Ollama und aktualisiere die Liste.'); return
        names=[m['name'] for m in models]
        if active['name'] not in names: st.warning('Das gespeicherte Modell ist nicht verfügbar. Bitte ein anderes Modell auswählen.')
        if active['digest'] and any(m['name']==active['name'] and m['digest']!=active['digest'] for m in models):
            st.warning('Das gespeicherte Modell wurde aktualisiert. Bitte erneut speichern.')
        chosen=st.radio('Installierte KI-Modelle',names,index=names.index(active['name']) if active['name'] in names else None,key='ai_choose_model',disabled=ai.MODEL_LOCK.locked())
        if st.button('Modell speichern',type='primary',key='ai_save',disabled=not chosen or ai.MODEL_LOCK.locked() or (chosen==active['name'] and active['digest']==next((m['digest'] for m in models if m['name']==chosen),None))):
            try:
                with st.spinner('Modell wird geprüft und gespeichert …'):
                    ai.save_model(chosen)
                state['fs_ai_saved']=True; st.rerun()
            except (ai.AIError,OSError,ValueError) as exc: st.error(str(exc) if isinstance(exc,ai.AIError) else 'Modellauswahl konnte nicht gespeichert werden.')
        if state.pop('fs_ai_saved',False): st.success('KI-Modell gespeichert.')
