"""Shared light workspace, navy header and white content cards."""
from contextlib import contextmanager
from fundspace.design.sizing import page_width
from html import escape

NAVY = '#16243A'
BLUE = '#2563EB'
SLATE = '#475569'
WHITE = '#FFFFFF'
BACKGROUND = '#F1F5F9'
HELP_BACKGROUND = '#F4F6FA'
LIGHT_TEXT = '#CBD5E1'
TEXT = '#182230'
MUTED = '#475569'
CSS = f'''
:root {{
  --fs-navy:{NAVY}; --fs-blue:{BLUE}; --fs-slate:{SLATE};
  --fs-page:{BACKGROUND}; --fs-card:{WHITE}; --fs-help:{HELP_BACKGROUND};
  --fs-light-text:{LIGHT_TEXT}; --fs-text:{TEXT}; --fs-muted:{MUTED};
  --fs-shell-gutter:clamp(24px,2.5vw,48px);
  --fs-pad:32px; --fs-group-gap:32px; --fs-section-gap:32px;
}}
[data-testid="stAppViewContainer"], [data-testid="stHeader"] {{background:var(--fs-page);}}
/* Light workspace with a separate navy header. */
.stApp, [data-testid="stApp"], [data-testid="stMain"], [data-testid="stMainBlockContainer"] {{background:var(--fs-page);}}
.block-container {{max-width:none !important;width:100%;box-sizing:border-box;padding:32px clamp(24px,2.5vw,48px) 48px;}}
.st-key-fs_shell {{container-name:fs-workspace;container-type:inline-size;}}
/* Centre form pages without constraining wide result tables. */
.st-key-fs_page_form {{width:100%;max-width:var(--fs-form-max) !important;margin-inline:auto;min-width:0;}}
.st-key-fs_page_wide {{width:100%;max-width:none;min-width:0;}}
.st-key-fs_page_form, .st-key-fs_page_form > [data-testid="stVerticalBlock"],
.st-key-fs_page_wide, .st-key-fs_page_wide > [data-testid="stVerticalBlock"] {{gap:var(--fs-section-gap) !important;}}
/* Keyed native containers, not HTML wrappers around Streamlit widgets. */
.st-key-fs_shell {{background:var(--fs-page);color:var(--fs-text);padding:0;min-width:0;}}
.st-key-fs_shell, .st-key-fs_shell > [data-testid="stVerticalBlock"] {{gap:var(--fs-section-gap) !important;}}
.st-key-fs_shell :is(h1,h2,h3,h4) {{color:var(--fs-navy);}}
.st-key-fs_shell [data-testid="stMarkdownContainer"] p {{color:var(--fs-text);line-height:1.6;}}
.st-key-fs_shell :is([data-testid="stCaptionContainer"],.stCaptionContainer), .st-key-fs_shell :is([data-testid="stCaptionContainer"],.stCaptionContainer) p {{color:var(--fs-muted);font-size:var(--fs-help-size);line-height:1.6;}}
.st-key-fs_shell [data-testid="stCaptionContainer"] :is(p,span) {{color:var(--fs-muted);}}
/* Subtly bordered white cards on the light workspace. */
.st-key-fs_shell [class*="st-key-fs_card_"], .st-key-fs_shell [class*="st-key-fs_section_"] {{background:var(--fs-card);color:var(--fs-text);border:1px solid #CBD5E1;border-radius:12px;min-width:0;}}
.st-key-fs_shell [class*="st-key-fs_card_"] {{padding:var(--fs-pad);}}
.st-key-fs_shell [class*="st-key-fs_section_"] {{overflow:hidden;}}
.st-key-fs_shell [class*="st-key-fs_section_"], .st-key-fs_shell [class*="st-key-fs_section_"] > [data-testid="stVerticalBlock"] {{gap:0 !important;}}
.st-key-fs_shell [class*="st-key-fs_body_"] {{padding:var(--fs-pad);min-width:0;}}
.st-key-fs_shell [class*="st-key-fs_card_"], .st-key-fs_shell [class*="st-key-fs_card_"] > [data-testid="stVerticalBlock"],
.st-key-fs_shell [class*="st-key-fs_body_"], .st-key-fs_shell [class*="st-key-fs_body_"] > [data-testid="stVerticalBlock"] {{gap:var(--fs-group-gap) !important;}}
.st-key-fs_shell :is([class*="st-key-fs_card_"],[class*="st-key-fs_body_"]) :is(h1,h2,h3,h4) {{color:var(--fs-navy);}}
.st-key-fs_shell :is([class*="st-key-fs_card_"],[class*="st-key-fs_body_"]) [data-testid="stMarkdownContainer"] p {{color:var(--fs-text);}}
.st-key-fs_shell :is([class*="st-key-fs_card_"],[class*="st-key-fs_body_"]) :is([data-testid="stCaptionContainer"],.stCaptionContainer) :is(p,span) {{color:var(--fs-muted);}}
.st-key-fs_shell :is([class*="st-key-fs_card_"],[class*="st-key-fs_body_"]) [data-testid="stWidgetLabel"] p {{color:var(--fs-navy);font-weight:500;}}
.st-key-fs_shell :is([class*="st-key-fs_card_"],[class*="st-key-fs_body_"]) [data-testid="stVerticalBlockBorderWrapper"] {{background:var(--fs-card);border-radius:12px;border-color:#CBD5E1;}}
.st-key-fs_shell [class*="st-key-fs_group_"] , .st-key-fs_shell [class*="st-key-fs_group_"] > [data-testid="stVerticalBlock"] {{gap:8px !important;}}
.st-key-fs_shell [class*="st-key-fs_heading_"] , .st-key-fs_shell [class*="st-key-fs_heading_"] > [data-testid="stVerticalBlock"] {{gap:8px !important;}}
/* Header is a separate native block followed by a padded body, so it meets the card edge. */
.st-key-fs_shell .fundspace-panel-title {{background:var(--fs-card);color:var(--fs-navy);border-bottom:1px solid #E2E8F0;border-radius:12px 12px 0 0;padding:24px 32px;margin:0;font-size:var(--fs-card-title-size);font-weight:700;line-height:1.6;}}
.st-key-fs_shell .fundspace-panel-title.active {{border-left:4px solid var(--fs-blue);}}
.st-key-fs_shell .fundspace-panel-title.pending {{background:var(--fs-help);color:var(--fs-muted);}}
.st-key-fs_shell .fundspace-panel-title :is(h2,h3) {{color:var(--fs-navy);font-size:var(--fs-card-title-size);font-weight:700;margin:0;padding:0;line-height:1.4;}}
.fundspace-panel-status {{display:block;font-size:14px;font-weight:400;margin-top:4px;}}
.fundspace-help {{max-width:100%;background:var(--fs-help);border-left:4px solid var(--fs-blue);border-radius:8px;padding:24px;color:var(--fs-navy);font-size:var(--fs-body-size);line-height:1.6;}}
.fundspace-help strong {{display:block;margin-bottom:8px;}}
.fundspace-help a {{color:var(--fs-blue);text-decoration:underline;}}
.fundspace-help a:focus-visible {{outline:2px solid var(--fs-blue);outline-offset:3px;}}
.st-key-fs_shell [data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {{color:var(--fs-text);}}
/* Size actual native controls, not the viewport or browser zoom. */
.st-key-fs_shell [data-testid="stWidgetLabel"] p {{font-size:var(--fs-body-size);line-height:1.6;}}
.st-key-fs_shell :is(input,textarea,[role="combobox"],[data-baseweb="select"]) {{font-size:var(--fs-body-size);}}
.st-key-fs_shell :is([data-baseweb="input"],[data-baseweb="select"] > div) {{min-height:var(--fs-control-height);}}
.st-key-fs_shell [data-testid="stRadio"] label p, .st-key-fs_shell [data-testid="stCheckbox"] label p {{font-size:var(--fs-body-size);}}
.st-key-fs_shell .st-key-fs_group_town_input {{max-width:720px;}}
.st-key-fs_shell [data-testid="stButton"] button, .st-key-fs_shell [data-testid="stDownloadButton"] button {{min-height:var(--fs-control-height);padding:10px 20px;}}
/* Native widget text keeps a light-on-blue primary action and dark-on-white secondary action. */
.st-key-fs_shell button[kind="primary"] {{background:var(--fs-blue);color:var(--fs-card);}}
.st-key-fs_shell button[kind="primary"] p {{color:var(--fs-card) !important;}}
.st-key-fs_shell button[kind="secondary"], .st-key-fs_shell button[kind="secondaryFormSubmit"], .st-key-fs_shell button[kind="secondary"] p, .st-key-fs_shell button[kind="secondaryFormSubmit"] p {{color:var(--fs-navy) !important;}}
.st-key-fs_shell button[kind="secondary"], .st-key-fs_shell button[kind="secondaryFormSubmit"] {{background:var(--fs-card);}}
.st-key-fs_shell button[kind="primaryFormSubmit"], .st-key-fs_shell button[kind="primaryFormSubmit"] p {{background:var(--fs-blue);color:var(--fs-card) !important;}}
.st-key-fs_shell button:disabled {{background:var(--fs-help) !important;color:var(--fs-muted) !important;border-color:#CBD5E1 !important;}}
.st-key-fs_shell button:disabled p {{color:var(--fs-muted) !important;}}
.st-key-fs_shell button:focus-visible {{outline:3px solid #60A5FA;outline-offset:3px;}}
.st-key-fs_wizard_nav {{border-top:1px solid #CBD5E1;padding-top:24px;}}
.st-key-fs_wizard_nav [data-testid="stColumn"]:last-child [data-testid="stVerticalBlock"] {{align-items:flex-end;}}
.st-key-fs_wizard_nav [data-testid="stColumn"]:last-child [data-testid="stButton"] {{display:flex;justify-content:flex-end;width:100% !important;}}
.st-key-fs_wizard_nav [data-testid="stColumn"]:last-child button {{margin-left:auto;width:auto !important;}}
.st-key-fs_wizard_nav button {{max-width:100%;white-space:normal;}}
.st-key-fs_wizard_nav button:disabled {{background:var(--fs-help) !important;color:var(--fs-muted) !important;border-color:#CBD5E1 !important;}}
.st-key-fs_wizard_nav button:disabled p {{color:var(--fs-muted) !important;}}
.st-key-fs_shell [data-testid="stMetric"] {{background:var(--fs-help);border:1px solid #CBD5E1;padding:16px;border-radius:12px;}}
/* Responsive groups reflow according to actual workspace width, not screen resolution. */
.st-key-fs_shell [class*="st-key-fs_split_"] [data-testid="stHorizontalBlock"] {{align-items:flex-start;gap:24px;}}
.st-key-fs_shell [class*="st-key-fs_split_"] [data-testid="stColumn"] {{min-width:0;}}
@container fs-workspace (max-width: 860px) {{
  .st-key-fs_shell [class*="st-key-fs_split_"] [data-testid="stHorizontalBlock"] {{flex-wrap:wrap;}}
  .st-key-fs_shell [class*="st-key-fs_split_"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{flex:1 1 100% !important;width:100% !important;min-width:0 !important;}}
}}
/* Horizontal native navigation; footer in normal flow, never overlays controls. */
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapseButton"] {{display:none !important;}}
[data-testid="stHeader"] {{display:none;}}
.block-container {{min-height:100dvh;padding-top:0 !important;padding-bottom:0 !important;display:flex;flex-direction:column;}}
.block-container > [data-testid="stVerticalBlock"] {{flex:1;min-height:100%;}}
.block-container > [data-testid="stVerticalBlock"] > .st-key-fs_footer {{margin-top:auto;}}
.block-container > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(style) {{display:none;}}
.st-key-fs_topnav, .st-key-fs_footer {{width:calc(100% + var(--fs-shell-gutter) + var(--fs-shell-gutter)) !important;max-width:none !important;margin-inline:calc(-1 * var(--fs-shell-gutter));box-sizing:border-box;background:var(--fs-navy);color:var(--fs-card);padding:18px 24px;border-radius:0;}}
/* Content-sized native tabs: no proportional columns or expanding spacer. */
.st-key-fs_topnav, .st-key-fs_topnav > [data-testid="stVerticalBlock"] {{display:flex;flex-direction:row !important;flex-wrap:wrap;align-items:center;justify-content:flex-start;gap:16px !important;}}
.st-key-fs_topnav > :is([data-testid="stElementContainer"],[data-testid="stLayoutWrapper"]),
.st-key-fs_topnav > [data-testid="stVerticalBlock"] > :is([data-testid="stElementContainer"],[data-testid="stLayoutWrapper"]) {{width:auto !important;flex:0 1 auto;max-width:100%;min-width:0;}}
.st-key-fs_topnav .fundspace-brand {{font-size:40px;line-height:1.1;border-right:1px solid #64748B;padding-right:24px;margin-right:8px;white-space:nowrap;}}
.st-key-fs_topnav button {{min-height:54px;width:auto !important;max-width:100%;padding:10px 12px;border:0;border-bottom:4px solid transparent;border-radius:0;white-space:nowrap;background:transparent !important;color:var(--fs-card);}}
.st-key-fs_topnav button[kind="primary"] {{color:#93C5FD;border-bottom-color:#60A5FA;}}
.st-key-fs_topnav button:hover {{background:#283B53 !important;}}
.st-key-fs_topnav button p {{color:inherit !important;font-size:17px;font-weight:700;}}
.st-key-fs_topnav button:focus-visible {{outline:3px solid #93C5FD;outline-offset:2px;}}
.st-key-fs_subnav {{border-bottom:1px solid #CBD5E1;padding-bottom:4px;}}
.st-key-fs_subnav, .st-key-fs_subnav > [data-testid="stVerticalBlock"],
.st-key-fs_form_actions, .st-key-fs_form_actions > [data-testid="stVerticalBlock"],
.st-key-fs_form_chips, .st-key-fs_form_chips > [data-testid="stVerticalBlock"] {{display:flex;flex-direction:row !important;flex-wrap:wrap;align-items:center;gap:12px !important;}}
:is(.st-key-fs_subnav,.st-key-fs_form_actions,.st-key-fs_form_chips) > :is([data-testid="stElementContainer"],[data-testid="stLayoutWrapper"]),
:is(.st-key-fs_subnav,.st-key-fs_form_actions,.st-key-fs_form_chips) > [data-testid="stVerticalBlock"] > :is([data-testid="stElementContainer"],[data-testid="stLayoutWrapper"]) {{width:auto !important;flex:0 1 auto;max-width:100%;min-width:0;}}
.st-key-fs_subnav button {{background:transparent !important;border:0;border-bottom:3px solid transparent;border-radius:0;color:var(--fs-slate);min-height:48px;}}
.st-key-fs_subnav button[kind="primary"] {{color:var(--fs-blue);border-bottom-color:var(--fs-blue);}}
.st-key-fs_subnav button p {{color:inherit !important;font-weight:700;}}
.st-key-fs_shell .st-key-fs_form_chips button {{border-radius:999px;min-height:44px;padding:8px 18px;white-space:normal;max-width:100%;}}
.st-key-fs_shell .st-key-fs_form_chips button[kind="primary"] {{background:var(--fs-blue);color:var(--fs-card);border-color:var(--fs-blue);}}
.st-key-fs_shell .st-key-fs_form_chips button[kind="secondary"] {{background:var(--fs-card);color:var(--fs-navy);border-color:#64748B;}}
.st-key-fs_shell .st-key-fs_form_chips button p {{color:inherit !important;font-weight:600;}}
.fs-status-row {{display:flex;flex-wrap:wrap;align-items:center;gap:12px 24px;color:var(--fs-light-text);font-size:var(--fs-help-size);}}
.fundspace-nav-heading {{color:var(--fs-light-text);font-size:var(--fs-meta-size);font-weight:700;letter-spacing:.06em;}}
.fs-status {{display:flex;align-items:center;flex-wrap:wrap;gap:8px;color:var(--fs-light-text);}}
.fs-status > div {{padding-left:8px;border-left:1px solid #64748B;}}
.fs-status-dot {{display:inline-block;width:8px;height:8px;border-radius:50%;background:#CBD5E1;}}
.fs-status-dot.configured {{background:#4ADE80;}}
.fs-footer-version {{margin-left:auto;color:var(--fs-light-text);font-size:var(--fs-meta-size);}}
/* The footer follows content and can grow on narrow displays. */
.block-container > [data-testid="stVerticalBlock"] > :is([data-testid="stLayoutWrapper"],[data-testid="stElementContainer"]):has(.st-key-fs_footer) {{margin-top:auto;}}
button {{min-height:44px;}} button:focus-visible {{outline:3px solid var(--fs-blue);outline-offset:3px;}}
[data-testid="stToolbar"], [data-testid="stAppDeployButton"], #MainMenu, footer {{display:none;}}
@media(max-width:700px) {{
  :root {{--fs-shell-gutter:16px;--fs-pad:16px;--fs-group-gap:16px;--fs-section-gap:24px;}}
  .block-container {{padding:24px 16px 32px;}}
  .st-key-fs_shell .fundspace-panel-title {{padding:16px;}}
}}
'''


def workspace():
    import streamlit as st
    return st.container(key='fs_shell', border=False)


def page_layout(page):
    import streamlit as st
    return st.container(key=f'fs_page_{page_width(page)}', border=False)


def split(key, widths=(3, 2)):
    """Responsive native columns; CSS stacks the keyed row in a narrow workspace."""
    import streamlit as st
    with st.container(key=f'fs_split_{key}', border=False):
        return st.columns(list(widths), gap='large')


def content_card(key):
    import streamlit as st
    return st.container(key=f'fs_card_{key}', border=False)


@contextmanager
def section(key, title, status='normal', level=3, show_active_status=True):
    import streamlit as st
    with st.container(key=f'fs_section_{key}', border=False):
        st.markdown(panel_title(title, status, level, show_active_status), unsafe_allow_html=True)
        with st.container(key=f'fs_body_{key}', border=False):
            yield


def heading(key, title, description=None):
    import streamlit as st
    with st.container(key=f'fs_heading_{key}', border=False):
        st.title(title)
        if description:
            st.caption(description)


def group(key):
    import streamlit as st
    return st.container(key=f'fs_group_{key}', border=False)


def panel_title(title, status='normal', level=3, show_active_status=True):
    if status not in ('normal','active','pending','done') or level not in (2,3):
        raise ValueError('Invalid panel state or heading level')
    labels={'active':'Aktueller Arbeitsbereich','pending':'Noch nicht verfügbar','done':'Abgeschlossen'}
    subtitle=f'<span class="fundspace-panel-status">{labels[status]}</span>' if status in labels and (status!='active' or show_active_status) else ''
    return f'<div class="fundspace-panel-title {status}"><h{level}>{escape(str(title))}</h{level}>{subtitle}</div>'


def help_box(title, text, lindas_link=False):
    link='<div><a href="https://lindas.admin.ch/">Weitere Informationen zu LINDAS</a></div>' if lindas_link else ''
    return f'<div class="fundspace-help"><strong>{escape(title)}</strong>{escape(text)}{link}</div>'


def scope_status(preview, fingerprint):
    ready=bool(preview and preview[0]==fingerprint and preview[1]>0)
    return ('done','active') if ready else ('active','pending')


# Shared accessibility rules apply to all pages, not only the analysis wizard.
CONTROL_BORDER = '#64748B'
FOCUS = '#2563EB'
SIDEBAR_FOCUS = '#93C5FD'
CSS += f"""
.st-key-fs_shell :is(h1,h2,h3,h4,h5,h6) {{font-weight:700;color:var(--fs-navy);}}
.st-key-fs_shell [data-testid="stWidgetLabel"] p {{color:var(--fs-navy);}}
.st-key-fs_shell [data-testid="stMetricLabel"] :is(p,span) {{color:var(--fs-navy);font-weight:700;white-space:normal;overflow-wrap:anywhere;}}
.st-key-fs_shell [data-testid="stMetricValue"] {{color:var(--fs-navy);}}
.st-key-fs_shell :is([data-baseweb="input"],[data-baseweb="select"] > div,[data-baseweb="textarea"]) {{border-color:{CONTROL_BORDER};}}
.st-key-fs_shell :is(input,textarea) {{color:var(--fs-text);}}
.st-key-fs_shell :is(input,textarea)::placeholder {{color:var(--fs-muted);opacity:1;}}
.st-key-fs_shell button:is([kind="secondary"],[kind="secondaryFormSubmit"]):not(:disabled) {{border-color:{CONTROL_BORDER};}}
.st-key-fs_shell button:is([kind="primary"],[kind="primaryFormSubmit"]):not(:disabled):hover {{background:#1D4ED8;}}
.st-key-fs_shell button:disabled {{opacity:1;}}
.st-key-fs_shell :is(button,input,textarea,[role="combobox"],a):focus-visible {{outline:3px solid {FOCUS};outline-offset:3px;}}
.st-key-fs_shell [data-testid="stProgress"] p {{color:var(--fs-navy);}}
"""

# v0.9.11: approved generous horizontal chrome and vertical wizard layout.
CSS += """
.st-key-fs_shell {padding-block:12px 32px;}
.st-key-fs_topnav {padding:20px var(--fs-shell-gutter);min-height:104px;}
.st-key-fs_subnav {width:calc(100% + var(--fs-shell-gutter) + var(--fs-shell-gutter)) !important;max-width:none !important;margin-inline:calc(-1 * var(--fs-shell-gutter));padding:8px var(--fs-shell-gutter);background:#EAF1F8;box-sizing:border-box;}
.st-key-fs_subnav button {min-height:48px;padding:8px 16px;border:0;border-radius:8px;color:var(--fs-navy);}
.st-key-fs_subnav button[kind="primary"] {background:#D1E5FA !important;color:var(--fs-navy);}
.st-key-fs_subnav button:hover {background:#DCE8F4 !important;}
.st-key-fs_subnav button p {font-size:17px;}
.st-key-fs_footer {padding:22px var(--fs-shell-gutter);min-height:80px;display:flex;justify-content:center;}
.fs-status-row {font-size:15px;gap:14px 24px;line-height:1.55;}
.fundspace-nav-heading,.fs-footer-version {font-size:15px;color:var(--fs-card);}
.fs-status-dot {width:12px;height:12px;flex:none;}
.fs-status > div {padding-left:12px;}
.st-key-fs_shell [data-testid="stWidgetLabel"] p {font-weight:700;}
.st-key-fs_shell [data-testid="stButton"] button p,.st-key-fs_shell [data-testid="stDownloadButton"] button p {font-weight:600;}
@media(max-width:700px) {
 :root {--fs-title-size:30px;--fs-card-title-size:22px;--fs-body-size:16px;}
 .st-key-fs_topnav .fundspace-brand {font-size:34px;border-right:0;padding-right:0;margin-right:0;}
 .st-key-fs_topnav button {padding:8px 12px;white-space:normal;}
 .st-key-fs_footer {padding-block:18px;}
 .fs-footer-version {margin-left:0;}
}
"""
