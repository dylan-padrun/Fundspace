"""Local-only visual identity; internal storage identifiers remain unchanged."""
from base64 import b64encode
from fundspace.design import sizing
from fundspace.design.font_setup import CACHE, FONTS, valid_font, valid_license, MAX_BYTES

PRODUCT_NAME = 'Fundspace'
VERSION = '0.9.22-rc.2'
WORDMARK = '<div class="fundspace-brand" aria-label="Fundspace">fundspace<span>.</span></div>'
CSS = sizing.CSS + '''
:root { --fundspace-ui: "Fundspace Inter", Inter, "Segoe UI", Arial, sans-serif; --fundspace-brand: "Fundspace Manrope", Manrope, "Fundspace Inter", Inter, "Segoe UI", Arial, sans-serif; }
html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"], input, textarea, button, [data-baseweb="select"], [data-baseweb="input"], [role="listbox"], [role="option"] {font-family:var(--fundspace-ui);}
[data-testid="stMarkdownContainer"] p {font-family:var(--fundspace-ui);font-size:var(--fs-body-size);line-height:1.6;}
[data-testid="stHeading"] h1, h1 {font-family:var(--fundspace-ui);font-size:var(--fs-title-size);font-weight:700;}
[data-testid="stHeading"] h2, h2 {font-family:var(--fundspace-ui);font-size:24px;font-weight:700;}
[data-testid="stHeading"] h3, h3 {font-family:var(--fundspace-ui);font-size:var(--fs-card-title-size);font-weight:700;}
[data-testid="stButton"] button p, [data-testid="stDownloadButton"] button p {font-family:var(--fundspace-ui);font-size:var(--fs-body-size);font-weight:500;}
[data-testid="stCaptionContainer"] p {font-family:var(--fundspace-ui);font-size:var(--fs-help-size);}
.fundspace-brand {font-family:var(--fundspace-brand);font-size:32px;font-weight:800;letter-spacing:-1.2px;line-height:1.2;color:#FFFFFF;}
.fundspace-brand span {color:#60A5FA;}
'''


def local_font_css(cache=CACHE):
    """Read local assets only; no HTTP request during application use."""
    rules = []
    for family, (_, _, weights) in FONTS.items():
        try:
            path = cache / (family + '.ttf')
            license_file = cache / (family + '-OFL.txt')
            if path.stat().st_size > MAX_BYTES or license_file.stat().st_size > MAX_BYTES:
                continue
            data = path.read_bytes()
            if not valid_font(data) or not valid_license(license_file.read_bytes()):
                continue
        except OSError:
            continue
        encoded = b64encode(data).decode('ascii')
        rules.append(f'@font-face {{font-family:"Fundspace {family}";src:url(data:font/ttf;base64,{encoded}) format("truetype");font-weight:{weights};font-style:normal;font-display:swap;}}')
    return "\n".join(rules)
