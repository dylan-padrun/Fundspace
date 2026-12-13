from fundspace.design import branding
from pathlib import Path


def test_branding_local_and_compatible():
    assert branding.PRODUCT_NAME == 'Fundspace'
    assert branding.VERSION == '0.9.22-rc.2'
    assert 'Manrope' in branding.CSS and 'Inter' in branding.CSS
    assert 'url(' not in branding.CSS and '@import' not in branding.CSS
    app = Path('src/fundspace/app.py').read_text(encoding='utf-8')
    assert 'page_title=branding.PRODUCT_NAME' in app
    settings = Path('src/fundspace/ui/ui_settings.py').read_text(encoding='utf-8')
    from fundspace import platform_support
    assert platform_support.SERVICE == 'FundraisingFinder'
    assert 'platform.get_password(user)' in settings
    assert 'platform.set_password(user,pw,backend)' in settings


def test_local_font_css(tmp_path):
    assert branding.local_font_css(tmp_path) == ''
    (tmp_path / 'Inter.ttf').write_bytes(b'\x00\x01\x00\x00' + b'x'*2048)
    assert branding.local_font_css(tmp_path) == ''
    (tmp_path / 'Inter-OFL.txt').write_bytes(b'SIL OPEN FONT LICENSE Version 1.1')
    css = branding.local_font_css(tmp_path)
    assert 'data:font/ttf;base64,' in css and 'Fundspace Inter' in css
    assert 'http' not in css and 'Fundspace Manrope' not in css


def test_font_install_cache_and_failure(tmp_path, monkeypatch):
    from fundspace.design import font_setup
    calls = []
    def fake_fetch(url, validator):
        calls.append(url)
        data = b'SIL OPEN FONT LICENSE Version 1.1' if url.endswith('OFL.txt') else b'\x00\x01\x00\x00' + b'x'*2048
        assert validator(data)
        return data
    monkeypatch.setattr(font_setup, 'fetch', fake_fetch)
    assert font_setup.install(tmp_path) == []
    assert len(calls) == 4
    assert font_setup.install(tmp_path) == []
    assert len(calls) == 4
    def fail(*args):
        raise OSError('offline')
    monkeypatch.setattr(font_setup, 'fetch', fail)
    assert font_setup.install(tmp_path / 'offline') == ['Inter', 'Manrope']
