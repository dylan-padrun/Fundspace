"""Shared wizard layout and plain-language descriptions."""

LABELS = ('Gemeinden', 'Rechtsformen', 'Trefferzahl', 'Umfang', 'Bestätigung')
COUNT_TEXT = ('Fundspace fragt LINDAS ab und zählt die unterschiedlichen Registerkennungen, die zu deinen ausgewählten Gemeinden und Rechtsformen passen. '
              'Bei allen Rechtsformen entfällt der Rechtsformfilter. Es werden noch keine Detaildaten heruntergeladen und keine Förderbewertungen erstellt.')
LINDAS_TEXT = ('LINDAS (Linked Data Service) ist ein öffentlicher Datendienst des Bundes. Fundspace nutzt die dort verfügbaren Handelsregister-Kerndaten, um passende Organisationen zu finden.')
ZEFIX_TEXT = ('Zefix ist der zentrale Firmenindex der Schweiz. Erst nach deiner Bestätigung verwendet Fundspace für diesen Download die öffentlich verfügbaren Zefix-Kerndaten in LINDAS: Name, Rechtsform, Sitz und, soweit vorhanden, Zweck. Automatische REST-Detailabfragen sind bis zur Klärung der Nutzungsbedingungen nicht aktiv.')
LIMIT_TEXT = ('Die Anzahl begrenzt die verarbeiteten Registereinträge, nicht die garantierte Anzahl gespeicherter Organisationen. Vorhandene öffentliche Registerdaten können bis zu 24 Stunden wiederverwendet werden; fehlende Angaben werden nicht erfunden. Externe Abrufe erfolgen nacheinander.')
COVERAGE_TEXT = ('Die Trefferzahl ist eine Momentaufnahme der Abfrage, keine Anzahl potenzieller Geldgeber. Organisationen ohne Handelsregistereintrag werden nicht erfasst. Die tatsächliche Registerabdeckung und Zuordnung sind noch nicht vollständig live geprüft.')

def criteria(params):
    towns = ', '.join(t['name'] for t in params['towns'])
    forms = 'Alle Rechtsformen' if params['all_forms'] else ', '.join((f.get('name') or {}).get('de') or str(f['uid']) for f in params['forms'])
    return towns, forms

def stepper_items(step, reached, labels=LABELS):
    """Each step is a native control; never unlock steps merely by visiting the stepper."""
    for i, label in enumerate(labels, 1):
        status = 'current' if i == step else 'done' if i < step else 'reached' if i <= reached else 'future'
        desc = {'current': 'Aktueller Schritt', 'done': 'Abgeschlossen',
                'reached': 'Bereits erreicht', 'future': 'Offen'}[status]
        yield i, label, status, desc, i == step or i > reached


from contextlib import contextmanager


@contextmanager
def wizard_body(step, reached, go):
    """Two native columns; navigation is presentation-only, guarded by the caller."""
    import streamlit as st
    with st.container(key='fs_vertical_wizard', border=False):
        left, right = st.columns([1, 2.7], gap='large')
        with left.container(key='fs_group_stepper', border=False):
            for i, label, status, desc, disabled in stepper_items(step, reached):
                with st.container(key=f'fs_step_{i}_{status}', border=False):
                    if st.button(label, key=f'step{i}', disabled=disabled, use_container_width=True):
                        go(i)
                    st.caption(desc)
        with right.container(key='fs_wizard_content', border=False):
            with st.container(key='fs_step_progress', border=False):
                st.caption(f'Schritt {step} von {len(LABELS)}')
            yield



CSS = """
/* Shared vertical process navigation. Only the two outer columns stack. */
.st-key-fs_vertical_wizard {width:100%;min-width:0;}
.st-key-fs_vertical_wizard > [data-testid="stHorizontalBlock"],
.st-key-fs_vertical_wizard > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] {align-items:flex-start;gap:24px !important;}
.st-key-fs_vertical_wizard > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
.st-key-fs_vertical_wizard > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {min-width:0 !important;}
.st-key-fs_shell .st-key-fs_group_stepper {background:var(--fs-card);border:1px solid #CBD5E1;border-radius:16px;padding:16px;box-sizing:border-box;min-width:0;}
.st-key-fs_shell .st-key-fs_group_stepper, .st-key-fs_shell .st-key-fs_group_stepper > [data-testid="stVerticalBlock"] {gap:8px !important;}
.st-key-fs_group_stepper [class*="st-key-fs_step_"] {position:relative;min-width:0;padding:8px 10px 12px;border-radius:12px;}
.st-key-fs_group_stepper [class*="st-key-fs_step_"] > [data-testid="stVerticalBlock"] {gap:0 !important;}
.st-key-fs_group_stepper [class*="st-key-fs_step_"][class*="_current"] {background:#E8F0FE;}
.st-key-fs_shell .st-key-fs_group_stepper [data-testid="stButton"] button {display:flex;align-items:center;justify-content:flex-start;gap:12px;width:100%;padding:4px 0;min-height:52px;border:0 !important;background:transparent !important;color:var(--fs-navy) !important;box-shadow:none;white-space:normal;text-align:left;}
.st-key-fs_shell .st-key-fs_group_stepper [data-testid="stButton"] button p {font-size:var(--fs-step-label);font-weight:700;color:var(--fs-navy) !important;line-height:1.35;overflow-wrap:anywhere;text-align:left;}
.st-key-fs_group_stepper button::before {content:var(--fs-step-number-text);display:grid;place-items:center;box-sizing:border-box;flex:none;width:var(--fs-step-size);height:var(--fs-step-size);border-radius:50%;border:1.5px solid #64748B;background:var(--fs-card);color:var(--fs-muted);font-size:var(--fs-step-number);font-weight:700;position:relative;z-index:1;}
.st-key-fs_group_stepper [class*="st-key-fs_step_"][class*="_done"] button::before {content:"✓";border-color:var(--fs-blue);color:var(--fs-blue);}
.st-key-fs_group_stepper [class*="st-key-fs_step_"][class*="_current"] button::before {background:var(--fs-blue);border-color:var(--fs-blue);color:white;}
.st-key-fs_group_stepper [class*="st-key-fs_step_"][class*="_reached"] button::before {border-color:var(--fs-blue);color:var(--fs-blue);}
.st-key-fs_group_stepper [class*="st-key-fs_step_"]::after {content:"";position:absolute;left:31px;top:57px;bottom:-14px;width:2px;background:#CBD5E1;pointer-events:none;}
.st-key-fs_group_stepper [class*="st-key-fs_step_5_"]::after {display:none;}
.st-key-fs_group_stepper button:not(:disabled):hover p {text-decoration:underline;}
.st-key-fs_group_stepper button:not(:disabled):hover::before {border-color:var(--fs-blue);box-shadow:0 0 0 3px #DBEAFE;}
.st-key-fs_shell .st-key-fs_group_stepper button:disabled {opacity:1;}
.st-key-fs_shell .st-key-fs_group_stepper [class*="st-key-fs_step_"] [data-testid="stCaptionContainer"] p {margin-left:56px;font-size:var(--fs-step-status);color:var(--fs-muted);line-height:1.4;overflow-wrap:anywhere;}
/* One content card with step number, task and controls. */
.st-key-fs_shell .st-key-fs_wizard_content {background:var(--fs-card);border:1px solid #CBD5E1;border-radius:16px;padding:clamp(20px,2.3vw,36px);min-width:0;box-sizing:border-box;}
.st-key-fs_wizard_content, .st-key-fs_wizard_content > [data-testid="stVerticalBlock"] {gap:16px !important;}
.st-key-fs_shell .st-key-fs_wizard_content [class*="st-key-fs_section_"] {border:0;border-radius:0;overflow:visible;}
.st-key-fs_shell .st-key-fs_wizard_content .fundspace-panel-title {padding:0 0 20px;border-left:0;border-radius:0;}
.st-key-fs_shell .st-key-fs_wizard_content .fundspace-panel-title :is(h2,h3) {font-size:clamp(24px,2vw,30px);line-height:1.3;}
.st-key-fs_shell .st-key-fs_wizard_content [class*="st-key-fs_body_"] {padding:24px 0 0;}
.st-key-fs_shell .st-key-fs_wizard_content .st-key-fs_group_town_input {max-width:none;}
.st-key-fs_shell .st-key-fs_step_progress [data-testid="stCaptionContainer"] p {font-size:var(--fs-step-progress);font-weight:600;}
.st-key-fs_shell .st-key-fs_wizard_content .st-key-fs_wizard_nav {padding-top:20px;}
@container fs-workspace (max-width: 850px) {
 .st-key-fs_vertical_wizard > [data-testid="stHorizontalBlock"], .st-key-fs_vertical_wizard > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] {flex-wrap:wrap !important;}
 .st-key-fs_vertical_wizard > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"], .st-key-fs_vertical_wizard > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {flex:1 1 100% !important;width:100% !important;}
}
""" + '\n'.join(f'.st-key-fs_group_stepper [class*="st-key-fs_step_{i}_"] {{ --fs-step-number-text:"{i}"; }}' for i in range(1,8))
