"""Historical file-writing fixtures; never used by the active application."""
import os,json,uuid,tempfile,datetime
from fundspace.storage import core,journal
def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf8') as f:
            json.dump(data,f,ensure_ascii=False); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def load(path,default=None):
    return json.loads(path.read_text(encoding='utf8')) if path.exists() else default
def new_job(params):
    p=core.ROOT/'researches'/uuid.uuid4().hex; p.mkdir(parents=True)
    core.save(p/'parameters.json',params); core.save(p/'state.json',{'status':'Konfiguriert','records':{},'pending':[],'errors':{},'discovered':[]}); return p
def state(p):
    with journal.LOCK:
        s=core.load(p/'state.json')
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

def _checkpoint(p,s):
    core.save(p/'state.json',{k:v for k,v in s.items() if k not in ('records','outcomes','journal_warning')})

def begin_journal(p,s):
    with journal.LOCK:
        path=p/'records.jsonl'; events,tail=journal.read(path)
        if len(events)!=s.get('_seq',0): raise ValueError('Arbeitsstand wurde gleichzeitig geändert.')
        journal.repair_tail(path,tail)
        if not events:
            journal.initialize(path,{'seq':1,'kind':'baseline','records':s['records']})
            s['_seq']=1
        s.pop('journal_warning',None)
        core._checkpoint(p,s)

def persist(p,s,changed_key=None):
    """Save a snapshot, or one changed record in a previously replayed batch."""
    with journal.LOCK:
        if changed_key is not None:
            path=p/'records.jsonl'
            if not path.exists() or journal.last_sequence(path)!=s.get('_seq'):
                raise ValueError('Arbeitsstand wurde gleichzeitig geändert oder das Journal fehlt.')
            seq=s['_seq']+1
            journal.append(path,{'seq':seq,'kind':'updates','records':{changed_key:s['records'][changed_key]}})
            s['_seq']=seq
            core._checkpoint(p,s)
            return
        if not (p/'records.jsonl').exists():
            if s.get('_seq',0): raise ValueError('Arbeitsjournal fehlt oder ist beschädigt.')
            core.save(p/'state.json',s); return
        old=core.state(p)
        if old.get('_seq')!=s.get('_seq'): raise ValueError('Arbeitsstand wurde gleichzeitig geändert.')
        changes={k:v for k,v in s['records'].items() if old['records'].get(k)!=v}
        if changes:
            core.begin_journal(p,s)
            seq=s['_seq']+1
            journal.append(p/'records.jsonl',{'seq':seq,'kind':'updates','records':changes}); s['_seq']=seq
        core._checkpoint(p,s)

def checkpoint(p,s):
    with journal.LOCK: core._checkpoint(p,s)

def commit_result(p,s,town,uri,record,outcome):
    with journal.LOCK:
        counters=dict(s.get('counters',{})); counters[outcome]=counters.get(outcome,0)+1
        event={'seq':s['_seq']+1,'kind':'result','town':town,'uri':uri,'cursor':uri,
               'record':record,'outcome':outcome,'processed':s.get('processed',0)+1,'counters':counters}
        journal.append(p/'records.jsonl',event)
        journal.apply(s,event,s['_seq'])


def manual(p,name,form,town,purpose,source):
    s=core.state(p); k='manual:'+uuid.uuid4().hex
    s['records'][k]={'name':name,'form':form,'town':town,'purpose':purpose,'source':'Manuell: '+source,'date':core.now()}
    core.persist(p,s)

def jobs():
    return sorted((core.ROOT/'researches').glob('*/state.json'),key=lambda j:j.stat().st_mtime,reverse=True)

def job_created(p):
    return datetime.datetime.fromtimestamp((p/'parameters.json').stat().st_mtime,datetime.timezone.utc).isoformat()

def enable(monkeypatch):
    for name in ('save','load','new_job','state','_checkpoint','begin_journal','persist','checkpoint','commit_result','manual','jobs','job_created'):
        monkeypatch.setattr(core,name,globals()[name],raising=False)
    monkeypatch.setattr(core, 'save_model_selection', lambda info: save(core.ROOT/'ai-model.json', info))
    monkeypatch.setattr(core, 'parameters', lambda p: load(p/'parameters.json'))
    monkeypatch.setattr(core, 'ai_provider', lambda: 'ollama')
