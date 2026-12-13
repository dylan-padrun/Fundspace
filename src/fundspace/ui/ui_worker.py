import streamlit as st
import threading
from fundspace.services import importer

@st.cache_resource
def worker_state():
    return {'thread':None,'stop':threading.Event(),'job':None,'lock':threading.Lock()}
def running():
    w=worker_state()
    return w['thread'] is not None and w['thread'].is_alive()
def launch(p):
    w=worker_state()
    with w['lock']:
        if running(): return
        w['stop'].clear()
        w['job'] = p
        errors = w.setdefault('storage_errors', set())
        errors.discard(p)

        def report_failure():
            errors.add(p)

        w['thread'] = threading.Thread(
            target=importer.run, args=(p, None, w['stop']),
            kwargs={'on_storage_error': report_failure}, daemon=True)
        w['thread'].start()

