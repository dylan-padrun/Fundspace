"""Regression checks for launch contracts and source layout."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def test_root_launchers_and_package_layout():
    assert not list(ROOT.glob('*.py'))
    assert not any((ROOT / name).exists() for name in ('install.sh', 'start.sh', 'Installieren.command', 'Starten.command'))
    for folder in ('ui', 'services', 'storage', 'design'):
        assert (ROOT / 'src' / 'fundspace' / folder / '__init__.py').is_file()
    install = (ROOT / 'Installieren.bat').read_text()
    start = (ROOT / 'Starten.bat').read_text()
    for script in (install, start):
        assert 'setlocal' in script
        assert 'cd /d "%~dp0"' in script
        assert 'set "PYTHONPATH=%~dp0src"' in script
    assert '-m fundspace.design.font_setup' in install
    assert '-m fundspace.web.start' in start
    assert (ROOT / '.streamlit' / 'config.toml').is_file()


def test_import_from_other_directory_without_changing_storage(tmp_path):
    env = dict(os.environ, PYTHONPATH=str(ROOT / 'src'), LOCALAPPDATA=str(tmp_path / 'local'), HOME=str(tmp_path / 'home'), XDG_DATA_HOME=str(tmp_path / 'xdg'))
    script = '''
from pathlib import Path
from fundspace.storage import core
from fundspace.platform_support import data_root
from fundspace.design import branding, font_setup, visual_system, wizard_layout
from fundspace.services import ai, importer, sources
from fundspace.ui import research_view, ui_messages
import os
assert core.ROOT == data_root()
assert importer.core is core and sources.core is core
assert branding.CACHE == font_setup.CACHE == Path(os.environ['PYTHONPATH']).parent / 'font-cache'
assert branding.VERSION == '0.9.22-rc.2'
assert not core.ROOT.exists()
'''
    subprocess.run([sys.executable, '-c', script], cwd=tmp_path, env=env, check=True, capture_output=True, text=True)
