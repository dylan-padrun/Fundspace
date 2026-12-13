import streamlit as st
import hashlib, json
from fundspace.storage import core
from fundspace.services import sources, request_control
from fundspace.design.visual_system import section, content_card, heading, group, help_box, scope_status
from fundspace.ui.ui_settings import setup
from fundspace.ui.ui_worker import running, launch
from fundspace.ui.ui_messages import explain
from fundspace.design.wizard_layout import LABELS, wizard_body, criteria, LIMIT_TEXT, COVERAGE_TEXT
from fundspace.ui.form_selection import selected_form_ids, toggle_form_id

def render():
    root=core.ROOT
    cat=core.load(root/'catalogs.json',{})
    state=st.session_state
    step=state.get('wizard_step',1) if cat else 0
    heading('wizard', 'Neue Recherche')
    def go(n):
        state['wizard_step']=n; st.rerun()
    def invalidate(n):
        state.pop('preview',None); state.pop('confirmed_params',None); state.pop('count_error',None); state['max_step']=n
    def nav(target,label,disabled=False):
        with st.container(key='fs_wizard_nav', border=False):
            left,right=st.columns(2)
            if left.button('Zurück',icon=':material/arrow_back:',disabled=step==1,use_container_width=False,key=f'back{step}'): go(step-1)
            if right.button(label,icon=':material/arrow_forward:',type='primary',disabled=disabled,use_container_width=False,key=f'next{step}'):
                state['max_step']=max(state.get('max_step',1),target); go(target)
    # Guard forward jumps before rendering, including stale or missing session data.
    params=state.get('wizard_params')
    fingerprint=hashlib.sha256(json.dumps(params,sort_keys=True).encode()).hexdigest() if params else None
    preview=state.get('preview')
    count_status, download_status=scope_status(preview, fingerprint)
    ready=bool(params and download_status=='active')
    if step>=3 and (not params or not params.get('forms')):
        invalidate(2); go(2); return
    if step>=3 and not ready:
        state.pop('confirmed_params',None)
        state['max_step']=min(state.get('max_step',3),3)
        if step>3: go(3); return
    if step==5:
        confirmed=state.get('confirmed_params')
        if not confirmed or any(confirmed.get(k)!=v for k,v in params.items()) or confirmed.get('estimated_total')!=preview[1] or not 1<=confirmed.get('limit',0)<=preview[1]:
            state.pop('confirmed_params',None); state['max_step']=4; go(4); return
    if step==0:
        with content_card('wizard_setup'): setup()
        return
    reached=max(step,min(len(LABELS),state.get('max_step',1)))
    with wizard_body(step,reached,go):
        if step==1:
            with section('wizard_towns', 'Wo möchtest du suchen?', 'active', 2, show_active_status=False):
                with group('town_input'):
                    options={str(t['bfsId']):t for t in sorted(cat['towns'],key=lambda t:t['name'])}
                    selected=st.multiselect('Gemeinden suchen',list(options),default=[k for k in state.get('wizard_towns',[]) if k in options],format_func=lambda k:options[k]['name']+' ('+options[k]['canton']+')',placeholder='z. B. Rapperswil-Jona')
                    if selected!=state.get('wizard_towns',[]): invalidate(1)
                    state['wizard_towns']=selected; state['wizard_town_data']=[options[k] for k in selected]
                    st.caption(f'{len(selected)} Gemeinden ausgewählt')
                st.markdown(help_box('Welche Standorte werden berücksichtigt?', 'Massgebend ist der eingetragene Sitz einer Organisation. Filialen und tatsächliche Geschäftsstandorte können davon abweichen.'), unsafe_allow_html=True)
            nav(2,'Weiter zu Rechtsformen',not selected or running())
        elif step==2:
            with section('wizard_forms', 'Welche Organisationen suchst du?', 'active', 2, show_active_status=False):
                forms=cat['forms']; label=lambda f:(f.get('name') or {}).get('de') or str(f['uid'])
                options={str(f['uid']):f for f in forms}
                chosen=selected_form_ids(options,state.get('wizard_all',False),state.get('wizard_custom_ids',[]))
                def apply_selection(ids):
                    ids=selected_form_ids(options,False,ids)
                    if ids!=chosen: invalidate(2)
                    state['wizard_all']=bool(options) and len(ids)==len(options)
                    state['wizard_custom_ids']=[] if state['wizard_all'] else ids
                    state['wizard_params']={'towns':state['wizard_town_data'],'forms':[options[k] for k in ids],'all_forms':state['wizard_all']}
                st.markdown('**Rechtsformen**')
                with st.container(key='fs_form_actions',border=False):
                    if st.button('Alle auswählen',key='fs_forms_all',disabled=len(chosen)==len(options)):
                        apply_selection(list(options)); st.rerun()
                    if st.button('Auswahl aufheben',key='fs_forms_none',disabled=not chosen):
                        apply_selection([]); st.rerun()
                with st.container(key='fs_form_chips',border=False):
                    for k,f in options.items():
                        active=k in chosen
                        if st.button(label(f),key='fs_form_'+k,type='primary' if active else 'secondary',icon=':material/check:' if active else None,help='Ausgewählt – abwählen' if active else 'Nicht ausgewählt – auswählen'):
                            apply_selection(toggle_form_id(chosen,k)); st.rerun()
                apply_selection(chosen)
                selected_forms=state['wizard_params']['forms']
                st.caption(f'{len(chosen)} von {len(options)} Rechtsformen ausgewählt')
                st.caption('Gewählte Gemeinden: '+', '.join(t['name'] for t in state['wizard_town_data']))
            nav(3,'Weiter zur Trefferzahl',not selected_forms)
        elif step==3:
            towns,forms=criteria(params)
            with section('wizard_count', 'Verfügbare Organisationen ermitteln', count_status, show_active_status=False):
                st.caption('Gemeinden: '+towns+' · Rechtsformen: '+forms)
                cfg=state.get('wizard_request_config',request_control.DEFAULT)
                speed_summary = st.empty()
                with st.expander('Abrufgeschwindigkeit ändern', expanded=False):
                    modes=list(request_control.MODES)
                    labels=[f'{request_control.MODES[m][0]} · {request_control.MODES[m][1]} Sekunden' if m!='custom' else 'Benutzerdefiniert' for m in modes]
                    mode=st.radio('Abrufgeschwindigkeit',labels,index=modes.index(cfg['mode']))
                    selected_mode=modes[labels.index(mode)]
                    custom=cfg['custom_seconds']
                    if selected_mode=='custom': custom=st.number_input('Wartezeit in Sekunden',min_value=5,max_value=120,value=custom,step=1)
                cfg=request_control.validated({'mode':selected_mode,'custom_seconds':int(custom)})
                state['wizard_request_config']=cfg
                speed_summary.caption(f"Abrufgeschwindigkeit: {request_control.MODES[cfg['mode']][0]} · {request_control.interval(cfg)} Sekunden")
                if st.button('Trefferzahl erneut ermitteln' if count_status=='done' else 'Trefferzahl ermitteln',type='secondary' if count_status=='done' else 'primary',disabled=running()):
                    invalidate(3)
                    try:
                        with st.spinner('LINDAS zählt passende Registereinträge …'), request_control.configured(cfg):
                            total=sources.count(params['towns'],None if params['all_forms'] else params['forms'])
                        state['preview']=(fingerprint,total)
                    except Exception as e:
                        state['count_error']=explain(e,'count')
                    st.rerun()
                if state.get('count_error'): st.error(state.pop('count_error'))
                preview=state.get('preview')
                if preview and preview[0]==fingerprint:
                    total=preview[1]; st.metric('Registertreffer laut LINDAS',total)
                    st.caption(COVERAGE_TEXT)
                    if total==0: st.info('Keine Treffer. Gehe zurück und ändere deine Auswahl.')
            nav(4,'Weiter zum Downloadumfang',not ready or running())
        elif step==4:
            total=preview[1]
            with section('wizard_scope', 'Downloadumfang festlegen', 'active', show_active_status=False):
                st.metric('Verfügbare Registereinträge',total)
                mode=st.radio('Downloadumfang',['Alle Registereinträge','Benutzerdefinierte Anzahl'],index=0 if state.get('scope') in ('Alle Organisationen','Alle Registereinträge') else 1)
                state['scope']=mode
                limit=total if mode=='Alle Registereinträge' else int(st.number_input('Maximale Anzahl Registereinträge',min_value=1,max_value=total,value=min(total,max(1,state.get('custom_limit',100))),step=1))
                if mode!='Alle Registereinträge': state['custom_limit']=limit
                state['confirmed_params']=dict(params,limit=limit,estimated_total=total)
                st.markdown(f'**Geplant: maximal {limit} verarbeitete Registereinträge.**')
                st.caption(LIMIT_TEXT)
            nav(5,'Weiter zur Bestätigung',running())
        elif step==5:
            params=state.get('confirmed_params')
            with section('wizard_confirm', 'Bereit für deine Recherche?', 'active', 2, show_active_status=False):
                towns,forms=criteria(params)
                cfg=state.get('wizard_request_config',request_control.DEFAULT)
                for title,value in [('Gemeinden',towns),('Rechtsformen',forms),('Registertreffer',str(params['estimated_total'])),('Downloadumfang','Maximal '+str(params['limit'])+' verarbeitete Registereinträge'),('Abrufgeschwindigkeit',f"{request_control.MODES[cfg['mode']][0]} · {request_control.interval(cfg)} Sekunden")]:
                    left,right=st.columns([1,2]); left.write(title); right.markdown('**'+value+'**')
                st.caption('Automatischer Schnittstellenschutz aktiv.')
            with st.container(key='fs_wizard_nav', border=False):
                left,right=st.columns(2)
                if left.button('Zurück',icon=':material/arrow_back:'): go(4)
                if right.button('Download starten',type='primary',disabled=running()):
                    try:
                        p=core.new_job(dict(params,created_at=core.now(),request_config=cfg)); launch(p); state['selected_job']=str(p)
                    except Exception as e: st.error(explain(e,'start'))
                    else:
                        state['research_detail'] = str(p)
                        state['page']='Meine Recherchen'; state['wizard_step']=1
                        for key in ('wizard_all','wizard_custom_ids','wizard_params','wizard_request_config'):
                            state.pop(key,None)
                        invalidate(1); st.rerun()

