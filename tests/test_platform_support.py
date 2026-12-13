"""Offline checks for paths, selected secure backends and Unix launchers."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace

import pytest
from fundspace import platform_support as ps
from fundspace.ui.ui_messages import explain

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('system,env,relative', [
    ('win32', {}, 'FundraisingFinderData'),
    ('darwin', {'LOCALAPPDATA': '/ignored'}, 'Library/Application Support/Fundspace'),
    ('linux', {'LOCALAPPDATA': '/ignored'}, '.local/share/fundspace'),
    ('linux', {'XDG_DATA_HOME': 'relative'}, '.local/share/fundspace'),
])
def test_platform_data_defaults(tmp_path, system, env, relative):
    target = ps.data_root(system, env, tmp_path)
    assert target == tmp_path / relative
    assert not target.exists()


def test_custom_data_root(tmp_path):
    base = tmp_path / 'local data'
    assert ps.data_root('win32', {'LOCALAPPDATA': str(base)}, tmp_path) == base / 'FundraisingFinderData'
    assert ps.data_root('linux', {'XDG_DATA_HOME': str(base)}, tmp_path) == base / 'fundspace'


@pytest.mark.parametrize('system,module,classname', [
    ('win32', 'keyring.backends.Windows', 'WinVaultKeyring'),
    ('darwin', 'keyring.backends.macOS', 'Keyring'),
    ('linux', 'keyring.backends.SecretService', 'Keyring'),
])
def test_explicit_secure_backend(monkeypatch, system, module, classname):
    calls = []
    class Backend:
        priority = 1
        def get_password(self, service, user):
            calls.append(('get', service, user))
            return 'test-password'
        def set_password(self, service, user, password):
            calls.append(('set', service, user, password))
    def fake_import(name):
        assert name == module
        return SimpleNamespace(**{classname: Backend})
    monkeypatch.setattr(ps, 'import_module', fake_import)
    original = ps.credential_backend
    monkeypatch.setattr(ps, 'credential_backend', lambda: original(system))
    ps.set_password('test-user', 'test-password')
    assert ps.get_password('test-user') == 'test-password'
    assert calls == [('set', 'FundraisingFinder', 'test-user', 'test-password'),
                     ('get', 'FundraisingFinder', 'test-user')]


@pytest.mark.parametrize('mode', ['missing', 'disabled', 'locked'])
def test_no_insecure_fallback(monkeypatch, mode):
    class Backend:
        priority = 0 if mode == 'disabled' else 1
        def get_password(self, *args):
            raise RuntimeError('sensitive internal detail')
        def set_password(self, *args):
            raise RuntimeError('sensitive internal detail')
    def fake_import(name):
        assert name == 'keyring.backends.SecretService'
        if mode == 'missing':
            raise ImportError('sensitive internal detail')
        return SimpleNamespace(Keyring=Backend)
    monkeypatch.setattr(ps, 'import_module', fake_import)
    original = ps.credential_backend
    monkeypatch.setattr(ps, 'credential_backend', lambda: original('linux'))
    for action in (lambda: ps.get_password('test-user'), lambda: ps.set_password('test-user', 'test-password')):
        with pytest.raises(ps.CredentialError) as exc:
            action()
        assert 'sensitive internal detail' not in explain(exc.value, 'connection')
        assert 'test-password' not in str(exc.value)


@pytest.mark.skipif(os.name == 'nt', reason='POSIX launcher execution')
@pytest.mark.parametrize('launcher', ['start.sh', 'Starten.command'])
def test_unix_start_contract(tmp_path, launcher):
    # Run shipped scripts from a different cwd and an installation path with spaces.
    # A fake interpreter records arguments without any network or real app startup.
    app = tmp_path / 'Fundspace test'
    app.mkdir()
    for name in ['start.sh', 'Starten.command']:
        shutil.copy2(ROOT / name, app / name)
    env = dict(os.environ, FS_TEST_LOG=str(tmp_path / 'calls'))
    cmd = ['/bin/sh', str(app / launcher)]
    missing = subprocess.run(cmd, cwd=tmp_path, env=env, capture_output=True, text=True)
    assert missing.returncode != 0 and 'Installationsskript' in missing.stderr
    python = app / '.venv/bin/python'
    python.parent.mkdir(parents=True)
    python.write_text('#!/bin/sh\nprintf "%s\\n" "$PWD|$PYTHONPATH|$*" >> "$FS_TEST_LOG"\n'
                      'if [ "$2" = fundspace.storage.migration ]; then exit "${FAIL_MIGRATION:-0}"; fi\n')
    python.chmod(0o755)
    failed = subprocess.run(cmd, cwd=tmp_path, env=dict(env, FAIL_MIGRATION='1'), capture_output=True)
    assert failed.returncode == 1
    log = Path(env['FS_TEST_LOG'])
    assert len(log.read_text().splitlines()) == 1
    log.unlink()
    subprocess.run(cmd, cwd=tmp_path, env=env, check=True, capture_output=True)
    lines = log.read_text().splitlines()
    assert lines == [f'{app}|{app}/src|-m fundspace.storage.migration',
                     f'{app}|{app}/src|-m streamlit run src/fundspace/app.py --server.address 127.0.0.1 --browser.gatherUsageStats false']


@pytest.mark.skipif(os.name == 'nt', reason='POSIX launcher execution')
@pytest.mark.parametrize('launcher', ['install.sh', 'Installieren.command'])
def test_unix_install_contract(tmp_path, launcher):
    app = tmp_path / 'app with spaces'
    app.mkdir()
    for name in ['install.sh', 'Installieren.command']:
        shutil.copy2(ROOT / name, app / name)
    bin_dir = tmp_path / 'bin'
    bin_dir.mkdir()
    fake = bin_dir / 'python3'
    fake.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$FS_TEST_LOG"\n'
                    'mkdir -p .venv/bin\ncp "$FS_TEST_INTERPRETER" .venv/bin/python\n')
    fake.chmod(0o755)
    interpreter = bin_dir / 'fake-venv-python'
    interpreter.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$FS_TEST_LOG"\n'
                           'if [ "$2" = pip ]; then exit "${FAIL_PIP:-0}"; fi\nexit 1\n')
    interpreter.chmod(0o755)
    log = tmp_path / 'install-log'
    env = dict(os.environ, PATH=str(bin_dir)+os.pathsep+os.environ['PATH'], FS_TEST_LOG=str(log), FS_TEST_INTERPRETER=str(interpreter))
    result = subprocess.run(['/bin/sh', str(app / launcher)], cwd=tmp_path, env=env, capture_output=True, text=True)
    assert result.returncode == 0 and 'Ersatzschriften' in result.stdout
    assert log.read_text().splitlines() == ['-m venv .venv', '-m pip install -r requirements.txt', '-m fundspace.design.font_setup']
    log.unlink()
    result = subprocess.run(['/bin/sh', str(app / launcher)], cwd=tmp_path, env=dict(env, FAIL_PIP='1'), capture_output=True)
    assert result.returncode == 1
    assert log.read_text().splitlines() == ['-m venv .venv', '-m pip install -r requirements.txt']


@pytest.mark.skipif(sys.platform != 'linux', reason='Real Linux SQLite activation')
def test_fresh_linux_database_outside_repository(tmp_path):
    data = tmp_path / 'xdg data'
    env = dict(os.environ, PYTHONPATH=str(ROOT / 'src'), XDG_DATA_HOME=str(data),
               HOME=str(tmp_path / 'home'), LOCALAPPDATA=str(tmp_path / 'ignored'))
    args = [sys.executable, '-m', 'fundspace.storage.migration']
    for _ in range(2):
        subprocess.run(args, cwd=tmp_path, env=env, check=True, capture_output=True, text=True)
    from fundspace.storage.sqlite_store import SQLiteStore
    db = data / 'fundspace' / 'fundspace.db'
    assert db.is_file()
    store = SQLiteStore(db)
    assert store.integrity_check() == (['ok'], [])
    assert store.recent_research_ids() == []
    assert not (tmp_path / 'ignored').exists()
