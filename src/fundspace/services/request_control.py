"""Single-user register request gate. No network activity until explicitly called."""
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import math
import os
import threading
import time
import requests
from fundspace.storage import core

MODES={'normal':('Standard',5),'gentle':('Schonend',10),'slow':('Besonders schonend',30),'custom':('Benutzerdefiniert',None)}
DEFAULT={'mode':'gentle','custom_seconds':15}
STOP=ContextVar('register_stop',default=None)
CONFIG=ContextVar('register_config',default=None)
LOCK=threading.Lock()
VIEW_LOCK=threading.Lock()
_VIEW={'phase':'idle','until':0,'seconds':10,'mode':'gentle'}

class Paused(Exception): pass
class Busy(Exception): pass
class Cooldown(Exception):
    def __init__(self,until):
        self.until=until
        super().__init__('Registerdienst: verbindliche Wartezeit aktiv.')


def validated(value):
    if not isinstance(value,dict): raise ValueError('Ungültige Abrufeinstellungen.')
    mode=value.get('mode'); custom=value.get('custom_seconds')
    if mode not in MODES or type(custom) is not int or not 5<=custom<=120:
        raise ValueError('Wartezeit muss zwischen 5 und 120 Sekunden liegen.')
    return {'mode':mode,'custom_seconds':custom}


def interval(value=None):
    s=(CONFIG.get() or DEFAULT) if value is None else validated(value)
    return MODES[s['mode']][1] or s['custom_seconds']


def _state():
    path=core.ROOT/'request-protection.json'
    missing=object()
    s=core.load(path,missing)
    if s is missing:
        # Preserve any still-active legacy job-specific server cooldown on upgrade.
        s={}
        for job in core.jobs():
            try:
                stamp=core.load(job,{}).get('retry_until')
                if stamp:
                    dt=datetime.fromisoformat(stamp)
                    if dt.tzinfo is None: dt=dt.replace(tzinfo=timezone.utc)
                    s['blocked_until']=max(s.get('blocked_until',0),dt.timestamp())
            except (OSError,ValueError,TypeError,AttributeError,OverflowError):
                # Damaged jobs remain individually protected by the existing journal guard.
                continue
    if not isinstance(s,dict): raise ValueError('Ungültiger Schnittstellenschutz.')
    for k in ('last_end','next_at','blocked_until'):
        v=s.get(k,0)
        if type(v) not in (int,float) or not math.isfinite(v) or v<0:
            raise ValueError('Ungültiger Schnittstellenschutz.')
    return s


def blocked_until():
    return _state().get('blocked_until',0)


def _save(s):
    core.save(core.ROOT/'request-protection.json',s)


def _view(**values):
    with VIEW_LOCK: _VIEW.update(values)


def snapshot():
    with VIEW_LOCK: return dict(_VIEW)


@contextmanager
def configured(value):
    token=CONFIG.set(validated(value))
    try: yield
    finally: CONFIG.reset(token)


@contextmanager
def cancellable(stop):
    token=STOP.set(stop)
    try: yield
    finally: STOP.reset(token)


def _check_stop():
    stop=STOP.get()
    if stop is not None and stop.is_set(): raise Paused()


def _wait(until,phase):
    _view(phase=phase,until=until)
    while True:
        _check_stop()
        left=until-time.time()
        if left<=0: return
        stop=STOP.get()
        if stop is None: time.sleep(min(left,0.5))
        elif stop.wait(min(left,0.5)): raise Paused()


@contextmanager
def _process_lock():
    """OS lock also prevents simultaneous requests from two local app processes."""
    from fundspace.platform_support import private_dir, private_file
    path=core.ROOT/'request.lock'; private_dir(path.parent)
    private_file(path, create=True)
    with path.open('a+b') as f:
        if f.tell()==0: f.write(b'0'); f.flush()
        f.seek(0)
        if os.name=='nt':
            import msvcrt
            try: msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            except OSError as e: raise Busy() from e
            try: yield
            finally:
                f.seek(0); msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
        else:
            import fcntl
            try: fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError as e: raise Busy() from e
            try: yield
            finally: fcntl.flock(f.fileno(),fcntl.LOCK_UN)


def retry_deadline(value,now):
    """HTTP Retry-After (seconds or date). Invalid values do not impose an additional deadline."""
    value=str(value or '').strip()
    try:
        if value.isascii() and value.isdigit():
            # Extremely large durations mean effectively indefinite blocking.
            digits=value.lstrip('0') or '0'
            if len(digits)>12: return 253402214399.0
            return min(now+int(digits),253402214399.0)
        dt=parsedate_to_datetime(value)
        if dt.tzinfo is None: dt=dt.replace(tzinfo=timezone.utc)
        return max(now,dt.timestamp())
    except (TypeError,ValueError,OverflowError): return 0


def send(call,timeout):
    """Throttle every actual request including retries, regardless of entry point.

    429/503 always pause for manual restart; other transient errors get at most
    two retries. A persisted preflight reservation covers ordinary process crashes.
    """
    _check_stop()
    if not LOCK.acquire(blocking=False): raise Busy()
    try:
        with _process_lock():
            config=CONFIG.get() or DEFAULT; seconds=interval(config)
            _view(seconds=seconds,mode=config['mode'])
            s=_state()
            if s.get('blocked_until',0)>time.time(): raise Cooldown(s['blocked_until'])
            for attempt in range(3):
                due=max(s.get('next_at',0),s.get('last_end',0)+seconds if s.get('last_end') else 0)
                _wait(due,'backoff' if attempt else 'waiting')
                _check_stop()
                # Reserve before sending, fail closed if local storage fails.
                s['next_at']=time.time()+timeout*2+seconds
                _save(s)
                _check_stop()
                _view(phase='request',until=0)
                response=None; failure=None
                try: response=call()
                except Exception as e: failure=e
                end=time.time()
                s.update(last_end=end,next_at=end+seconds,blocked_until=0)
                code=getattr(response,'status_code',None)
                if code in (429,503):
                    deadline=retry_deadline(response.headers.get('Retry-After'),end)
                    s['blocked_until']=deadline if deadline>end else 0
                    s['next_at']=max(s['next_at'],s['blocked_until'])
                    _save(s)
                    return response  # adapter raises HTTPError; importer pauses
                transient=isinstance(failure,(requests.ConnectionError,requests.Timeout)) or code in (500,502,504)
                # Respect Retry-After also on other responses, even without retries.
                header=response.headers.get('Retry-After') if response is not None else None
                if header:
                    deadline=retry_deadline(header,end)
                    if deadline>end:
                        s['blocked_until']=deadline
                        s['next_at']=max(s['next_at'],deadline)
                        _save(s)
                        if failure: raise failure
                        return response
                if transient:
                    backoff=max(seconds,15*2**attempt)
                    s['next_at']=end+backoff
                    if attempt==2: s['next_at']=end+seconds
                _save(s)
                if transient and attempt<2: continue
                if failure: raise failure
                return response
    finally:
        _view(phase='idle',until=0)
        LOCK.release()
