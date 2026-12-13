"""Fetch public OFL font assets at installation time only, not at app startup."""
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote
import os
import tempfile

CACHE = Path(__file__).resolve().parents[3] / 'font-cache'
BASE = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
FONTS = {'Inter': ('inter', 'Inter[opsz,wght].ttf', '100 900'),
         'Manrope': ('manrope', 'Manrope[wght].ttf', '200 800')}
MAX_BYTES = 8 * 1024 * 1024


def valid_font(data):
    return len(data) > 1024 and data[:4] in (b'\x00\x01\x00\x00', b'OTTO')


def valid_license(data):
    return b'SIL OPEN FONT LICENSE' in data.upper() and b'1.1' in data


def fetch(url, validator):
    with urlopen(url, timeout=20) as response:
        if not response.geturl().startswith('https://raw.githubusercontent.com/google/fonts/'):
            raise ValueError('Unerwartete Downloadquelle')
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or not validator(data):
        raise ValueError('Ungueltige Schrift- oder Lizenzdatei')
    return data


def atomic_write(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(data)
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def install(cache=CACHE):
    cache.mkdir(parents=True, exist_ok=True)
    failed = []
    for family, (directory, filename, _) in FONTS.items():
        font = cache / (family + '.ttf')
        license_file = cache / (family + '-OFL.txt')
        try:
            if (font.exists() and license_file.exists() and valid_font(font.read_bytes())
                    and valid_license(license_file.read_bytes())):
                continue
            license_data = fetch(BASE + directory + '/OFL.txt', valid_license)
            font_data = fetch(BASE + directory + '/' + quote(filename), valid_font)
            atomic_write(license_file, license_data)
            atomic_write(font, font_data)
        except (OSError, ValueError) as exc:
            failed.append(family)
            print(f'{family}: Schrift konnte nicht geladen werden ({type(exc).__name__}).')
    return failed


if __name__ == '__main__':
    missing = install()
    if missing:
        print('Fundspace bleibt mit Ersatzschriften nutzbar. Installation erneut ausfuehren, um Schriften nachzuladen.')
    else:
        print('Schriften und Lizenzhinweise lokal verfuegbar.')
    raise SystemExit(bool(missing))
