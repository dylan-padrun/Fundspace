"""Central UI dimensions in CSS pixels; browser zoom remains native."""
FORM_MAX = 1600
SIDEBAR_WIDTH = 280

CSS = f"""
:root {{
  --fs-form-max:{FORM_MAX}px;
  --fs-sidebar-width:{SIDEBAR_WIDTH}px; --fs-sidebar-pad:24px;
  --fs-title-size:36px; --fs-card-title-size:24px;
  --fs-body-size:17px; --fs-help-size:15px; --fs-meta-size:12px;
  --fs-control-height:52px; --fs-icon-size:20px; --fs-step-size:44px;
  --fs-step-number:18px; --fs-step-label:18px; --fs-step-status:14px;
  --fs-step-progress:16px; --fs-step-gap:12px;
  --fs-nav-item-gap:16px; --fs-nav-group-gap:40px; --fs-sidebar-status-gap:10px;
}}
"""

def page_width(page):
    """Research and analysis results need the complete available width."""
    return 'wide' if page in ('Meine Recherchen', 'KI-Bewertungen') else 'form'
