"""Windows runtime support and isolated storage checks on the Linux test host."""
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest
from fundspace import platform_support as ps
from fundspace.services.user_messages import explain

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('system,env,relative', [
    ('win32', {}, 'FundraisingFinderData'),
    ('linux', {'LOCALAPPDATA': '/ignored'}, '.local/share/fundspace'),
    ('linux', {'XDG_DATA_HOME': 'relative'}, '.local/share/fundspace'),
])
def test_data_root_for_windows_and_test_host(tmp_path, system, env, relative):
    target = ps.data_root(system, env, tmp_path)
    assert target == tmp_path / relative
    assert not target.exists()


def test_custom_data_root(tmp_path):
    base = tmp_path / 'local data'
    assert ps.data_root('win32', {'LOCALAPPDATA': str(base)}, tmp_path) == base / 'FundraisingFinderData'
    # The Linux path only isolates storage tests on this development host.
    assert ps.data_root('linux', {'XDG_DATA_HOME': str(base)}, tmp_path) == base / 'fundspace'


def test_windows_credential_manager_backend(monkeypatch):
    calls = []

    class Backend:
        priority = 1

        def get_password(self, service, user):
            calls.append(('get', service, user))
            return 'test-password'

        def set_password(self, service, user, password):
            calls.append(('set', service, user, password))

    def fake_import(name):
        assert name == 'keyring.backends.Windows'
        return SimpleNamespace(WinVaultKeyring=Backend)

    monkeypatch.setattr(ps, 'import_module', fake_import)
    backend = ps.credential_backend('win32')
    monkeypatch.setattr(ps, 'credential_backend', lambda: backend)
    ps.set_password('test-user', 'test-password')
    assert ps.get_password('test-user') == 'test-password'
    assert calls == [('set', 'FundraisingFinder', 'test-user', 'test-password'),
                     ('get', 'FundraisingFinder', 'test-user')]


@pytest.mark.parametrize('system', ['darwin', 'linux', 'cygwin'])
def test_only_windows_is_a_supported_runtime(system):
    with pytest.raises(RuntimeError, match='nur unter Windows'):
        ps.require_windows(system)
    if system == 'linux':
        # Linux data paths exist only for isolated repository tests, not app startup.
        assert ps.data_root(system, {}, Path('/tmp')) == Path('/tmp/.local/share/fundspace')
    else:
        with pytest.raises(RuntimeError, match='nur unter Windows'):
            ps.data_root(system, {}, Path('/tmp'))
    with pytest.raises(ps.CredentialError, match='nur unter Windows'):
        ps.credential_backend(system)


@pytest.mark.parametrize('mode', ['missing', 'disabled', 'locked'])
def test_no_insecure_fallback(monkeypatch, mode):
    class Backend:
        priority = 0 if mode == 'disabled' else 1

        def get_password(self, *args):
            raise RuntimeError('sensitive internal detail')

        def set_password(self, *args):
            raise RuntimeError('sensitive internal detail')

    def fake_import(name):
        assert name == 'keyring.backends.Windows'
        if mode == 'missing':
            raise ImportError('sensitive internal detail')
        return SimpleNamespace(WinVaultKeyring=Backend)

    monkeypatch.setattr(ps, 'import_module', fake_import)
    original = ps.credential_backend
    monkeypatch.setattr(ps, 'credential_backend', lambda: original('win32'))
    for action in (lambda: ps.get_password('test-user'), lambda: ps.set_password('test-user', 'test-password')):
        with pytest.raises(ps.CredentialError) as exc:
            action()
        assert 'sensitive internal detail' not in explain(exc.value, 'connection')
        assert 'test-password' not in str(exc.value)


@pytest.mark.skipif(sys.platform != 'linux', reason='Isolated Linux development-host storage test')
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
