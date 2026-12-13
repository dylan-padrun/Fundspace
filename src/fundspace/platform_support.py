"""Windows app paths and Credential Manager access (no plaintext fallback)."""
import os
import sys
import stat
from pathlib import Path
from importlib import import_module

SERVICE = 'FundraisingFinder'  # keep existing Windows credentials accessible
_BACKENDS = {
    'win32': ('keyring.backends.Windows', 'WinVaultKeyring', 'Windows Credential Manager'),
}


class CredentialError(ValueError):
    """Safe user-facing credential error, never containing secret material."""


def require_windows(platform=None):
    """Reject application startup on platforms outside the supported Windows target."""
    platform = sys.platform if platform is None else platform
    if platform != 'win32':
        raise RuntimeError('Fundspace wird nur unter Windows unterstützt.')


def data_root(platform=None, environ=None, home=None):
    platform = sys.platform if platform is None else platform
    environ = os.environ if environ is None else environ
    home = Path.home() if home is None else Path(home)
    if platform == 'win32':
        return Path(environ.get('LOCALAPPDATA') or home) / 'FundraisingFinderData'
    # Linux is retained only as a temporary storage root for this repository's test host.
    # Both supported application entry points call require_windows() before startup.
    if platform == 'linux':
        base = Path(environ.get('XDG_DATA_HOME') or home / '.local' / 'share')
        if not base.is_absolute():  # XDG specifies absolute paths only
            base = home / '.local' / 'share'
        return base / 'fundspace'
    raise RuntimeError('Fundspace wird nur unter Windows unterstützt.')


class PrivateStorageError(ValueError):
    """Private storage cannot be safely opened."""


def _private_check(path, directory):
    info = path.lstat()
    if (not (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))
            or (hasattr(path, 'is_junction') and path.is_junction())
            or (os.name == 'posix' and (info.st_uid != os.getuid() or (not directory and info.st_nlink != 1)))):
        raise PrivateStorageError('Privater Datenpfad enthält eine Verknüpfung oder fremde Datei. Bitte Datenordner prüfen.')
    return info


def _restrict(path, directory):
    info = _private_check(path, directory)
    mode = 0o700 if directory else 0o600
    if os.name != 'posix' or stat.S_IMODE(info.st_mode) == mode:
        return
    # Descriptor-based permission change: never chmod a replaced symlink.
    flags = os.O_RDONLY | os.O_NOFOLLOW | (os.O_DIRECTORY if directory else os.O_NONBLOCK)
    fd = os.open(path, flags)
    try:
        opened = os.fstat(fd)
        if (opened.st_dev, opened.st_ino, opened.st_uid, opened.st_nlink) != (info.st_dev, info.st_ino, info.st_uid, info.st_nlink):
            raise PrivateStorageError('Privater Datenpfad wurde gleichzeitig geändert.')
        os.fchmod(fd, mode)
    finally:
        os.close(fd)


def private_dir(path):
    path = Path(path)
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    _restrict(path, True)
    return path


def private_file(path, *, create=False):
    path = Path(path)
    if create:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError: pass
        else: os.close(fd)
    _restrict(path, False)
    return path


def protect_private_tree(path):
    """Only dedicated application-owned trees, never their parents or linked targets."""
    path = private_dir(path)
    if os.name != 'posix': return
    entries = [(entry, stat.S_ISDIR(entry.lstat().st_mode)) for entry in path.rglob('*')]
    for entry, directory in entries:
        _private_check(entry, directory)
    for entry, directory in entries:
        _restrict(entry, directory)


def credential_label(platform=None):
    return 'Windows Credential Manager'


def credential_backend(platform=None):
    platform = sys.platform if platform is None else platform
    try:
        require_windows(platform)
    except RuntimeError as exc:
        raise CredentialError(str(exc)) from None
    try:
        module, name, _ = _BACKENDS[platform]
        backend = getattr(import_module(module), name)()
        if backend.priority <= 0:
            raise RuntimeError('Backend unavailable')
        return backend
    except Exception:
        raise CredentialError(f'{credential_label(platform)} ist nicht verfügbar. Bitte den sicheren Passwortspeicher einrichten bzw. entsperren.') from None


def get_password(user):
    if not user:
        raise CredentialError('Zefix-Zugang in Einstellungen hinterlegen.')
    backend = credential_backend()
    try:
        password = backend.get_password(SERVICE, user)
    except Exception:
        raise CredentialError(f'{credential_label()} konnte nicht gelesen werden. Bitte den Passwortspeicher entsperren.') from None
    if not password:
        raise CredentialError('Zefix-Zugang in Einstellungen hinterlegen.')
    return password


def set_password(user, password, backend=None):
    backend = credential_backend() if backend is None else backend
    try:
        backend.set_password(SERVICE, user, password)
    except Exception:
        raise CredentialError(f'{credential_label()} konnte das Passwort nicht speichern. Bitte den Passwortspeicher prüfen.') from None


_OPENAI_CREDENTIAL = ('Fundspace.OpenAI', 'api-key')


def _read_openai_key():
    backend = credential_backend()
    try:
        key = backend.get_password(*_OPENAI_CREDENTIAL)
    except Exception:
        raise CredentialError('Der OpenAI-Schlüssel konnte nicht gelesen werden.') from None
    return key


def openai_key_saved():
    return bool(_read_openai_key())


def openai_key():
    key = _read_openai_key()
    if not key:
        raise CredentialError('Bitte hinterlege den OpenAI-API-Schlüssel in den Einstellungen.')
    return key


def save_openai_key(key):
    key = key.strip()
    if not key.startswith('sk-') or not key.isascii() or not key.isprintable() or any(c.isspace() for c in key):
        raise CredentialError('Bitte gib einen gültigen OpenAI-API-Schlüssel ein.')
    backend = credential_backend()
    try:
        backend.set_password(*_OPENAI_CREDENTIAL, key)
    except Exception:
        raise CredentialError('Der OpenAI-Schlüssel konnte nicht gespeichert werden.') from None


def remove_openai_key():
    backend = credential_backend()
    try:
        if backend.get_password(*_OPENAI_CREDENTIAL):
            backend.delete_password(*_OPENAI_CREDENTIAL)
    except Exception:
        raise CredentialError('Der OpenAI-Schlüssel konnte nicht entfernt werden.') from None
