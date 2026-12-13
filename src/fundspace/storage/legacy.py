"""Read-only replay of original JSON/JSONL files for migration."""
import json
from fundspace.storage import journal
def load(path,default=None):
    return json.loads(path.read_text(encoding='utf8')) if path.exists() else default
def state(p):
    with journal.LOCK:
        s=load(p/'state.json')
        events,tail=journal.read(p/'records.jsonl')
        if not isinstance(s,dict) or not isinstance(s.get('status'),str): raise ValueError('Arbeitsstand fehlt oder ist beschädigt.')
        checkpoint=s.get('_seq',0)
        if type(checkpoint) is not int or checkpoint<0 or checkpoint>len(events): raise ValueError('Arbeitsjournal fehlt oder ist beschädigt.')
        if not events and not isinstance(s.get('records'),dict): raise ValueError('Arbeitsstand enthält keine gültigen Organisationsdaten.')
        s.setdefault('records',{}); s.setdefault('outcomes',{})
        for event in events: journal.apply(s,event,checkpoint)
        if not isinstance(s['records'],dict) or any(not isinstance(r,dict) for r in s['records'].values()) or not isinstance(s['outcomes'],dict):
            raise ValueError('Arbeitsstand enthält ungültige Organisationsdaten.')
        if tail: s['journal_warning']='Unvollständiger letzter Journaleintrag; bestätigte Einträge bleiben erhalten.'
        return s

