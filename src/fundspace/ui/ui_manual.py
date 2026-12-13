import streamlit as st
from fundspace.storage import core
from fundspace.ui.ui_worker import worker_state, running
from fundspace.ui.ui_messages import explain

def render(p):
    with st.expander('Organisation manuell ergänzen'):
        with st.form('manual'):
            n=st.text_input('Organisation'); f=st.text_input('Rechtsform / Typ'); t=st.text_input('Ort'); z=st.text_area('Zweck / Tätigkeit'); q=st.text_input('Quelle')
            if st.form_submit_button('Hinzufügen'):
                if not n.strip() or not q.strip(): st.error('Bitte gib einen Namen und eine Quelle ein.'); return
                with worker_state()['lock']:
                    if running(): st.warning('Bitte beende oder pausiere zuerst den Download.'); return
                    try: core.manual(p,n,f,t,z,q)
                    except Exception: st.error('Die Organisation konnte nicht gespeichert werden. Bitte versuche es erneut.'); return
                st.rerun()
