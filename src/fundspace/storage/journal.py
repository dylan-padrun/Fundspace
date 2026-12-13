"""Append-only result transactions; JSON checkpoint remains small during import."""
import json
import os
import threading

LOCK = threading.RLock()


def read(path):
    events = []
    if not path.exists():
        return events, b''
    with path.open('rb') as f:
        for line in f:
            if not line.endswith(b'\n'):
                return events, line
            event = json.loads(line)
            if not isinstance(event,dict) or type(event.get('seq')) is not int or event['seq'] != len(events) + 1:
                raise ValueError('Arbeitsjournal: ungültige Reihenfolge.')
            events.append(event)
    return events, b''



def last_sequence(path):
    """Read only the final complete event; a torn tail requires recovery first.

    Call under LOCK, after a full replay at the beginning of a batch. The
    application supports one process per local data directory.
    """
    with path.open('rb') as f:
        end = f.seek(0, os.SEEK_END)
        if not end:
            raise ValueError('Arbeitsjournal ist leer.')
        f.seek(end - 1)
        if f.read(1) != b'\n':
            raise ValueError('Arbeitsjournal enthält einen unvollständigen Eintrag.')
        pos = end - 1
        chunks = []
        while pos:
            size = min(8192, pos)
            pos -= size
            f.seek(pos)
            block = f.read(size)
            boundary = block.rfind(b'\n')
            if boundary >= 0:
                chunks.append(block[boundary + 1:])
                break
            chunks.append(block)
        event = json.loads(b''.join(reversed(chunks)))
        seq = event.get('seq') if isinstance(event, dict) else None
        if type(seq) is not int or seq < 1:
            raise ValueError('Arbeitsjournal: ungültige Reihenfolge.')
        return seq


def append(path, event):
    data = (json.dumps(event, ensure_ascii=False) + '\n').encode('utf8')
    with path.open('ab') as f:
        f.write(data); f.flush(); os.fsync(f.fileno())


def initialize(path, event):
    import tempfile
    fd,tmp=tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write((json.dumps(event,ensure_ascii=False)+'\n').encode('utf8')); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def repair_tail(path, tail):
    if not tail:
        return
    # Retain damaged bytes for diagnosis; never silently treat them as a result.
    import uuid
    backup = path.with_name('journal-tail-' + uuid.uuid4().hex + '.bak')
    with backup.open('xb') as f:
        f.write(tail); f.flush(); os.fsync(f.fileno())
    with path.open('r+b') as f:
        f.truncate(path.stat().st_size - len(tail)); f.flush(); os.fsync(f.fileno())


def apply(s, event, checkpoint):
    kind = event['kind']
    if kind == 'baseline':
        s['records'].update(event['records'])
    elif kind == 'updates':
        s['records'].update(event['records'])
    elif kind == 'result':
        uri = event['uri']
        if event['record'] is not None:
            s['records'][uri] = event['record']
        s.setdefault('outcomes', {})[uri] = event['outcome']
        if event['seq'] > checkpoint:
            s['processed'] = event['processed']
            s['counters'] = event['counters']
            progress = s.setdefault('progress', {}).setdefault(event['town'], {'done':False,'pending':[],'cursor':''})
            progress['cursor'] = event['cursor']
            progress['pending'] = [x for x in progress['pending'] if x > event['cursor']]
    else:
        raise ValueError('Arbeitsjournal: unbekannter Ereignistyp.')
    s['_seq'] = event['seq']
