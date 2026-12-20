import json,uuid,hashlib,datetime,re
from pathlib import Path
from fundspace.storage import journal as journal
from fundspace.storage.sqlite_store import SQLiteStore, DATABASE_NAME, StorageError
import sqlite3 as sqlite3
from fundspace.services.assessment_rules import RULE_VERSION, STATUSES, STATUS_ORDER, valid_research_needed
from fundspace.platform_support import data_root
ROOT=data_root()
HEADERS=['Organisation','Rechtsform / Typ','Ort','Zweck / Tätigkeit','Bewertung','Begründung']
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()

def store():
    return SQLiteStore(ROOT / DATABASE_NAME)

def _job_id(p):
    p=Path(p)
    if p.parent != ROOT/'researches' or not p.name: raise StorageError('Ungültige Recherchekennung.')
    return p.name

def jobs():
    # Virtual job handles retain the existing UI/session contract, not disk paths.
    return [ROOT/'researches'/k/'state.json' for k in store().recent_research_ids()]

def research_summaries(*, include_state=False):
    rows = store().research_summaries()
    return [(ROOT / 'researches' / key, params, created,
             state if include_state or state is None else state['status'], count)
            for key, params, created, state, count in rows]


def is_partial(state, params):
    """Use the same definition in the UI, API and Excel download."""
    counters = state.get('counters', {})
    limit, total = params.get('limit'), params.get('estimated_total')
    return (state['status'] != 'Abgeschlossen'
            or bool(counters.get('review') or counters.get('missing'))
            or (limit is not None and total is not None and limit < total))


def research_overview(p):
    return store().research_overview(_job_id(p))


def job_created(p):
    return store().created_at(_job_id(p))

def load(path,default=None):
    path=Path(path); db=store()
    if path.parent==ROOT:
        if path.name=='profiles.json': return profiles()
        if path.name=='settings.json':
            user=db.setting('user',None); return {'user':user} if user is not None else default
        if path.name in ('catalogs.json','connection-status.json','ai-model.json'):
            return db.setting(path.stem,default)
        if path.name=='request-protection.json':
            missing=object(); value=db.request_state(missing)
            if value is missing: raise StorageError('Gespeicherter Anfragezustand fehlt. Bitte Sicherung prüfen.')
            return value
    if path.parent.parent==ROOT/'researches':
        if path.name=='parameters.json': return parameters(path.parent)
        if path.name=='state.json': return state(path.parent)
    raise StorageError('Unbekannter lokaler Datenzugriff.')

def save(path,data):
    path=Path(path); db=store()
    if path.parent==ROOT:
        if path.name=='settings.json':
            if not isinstance(data,dict) or set(data)!={'user'}: raise StorageError('Ungültige Zugangseinstellungen.')
            return db.save_setting('user',data['user'])
        if path.name in ('catalogs.json','connection-status.json','ai-model.json'):
            return db.save_setting(path.stem,data)
        if path.name=='request-protection.json': return db.save_request_state(data)
        if path.name=='profiles.json':
            if not isinstance(data,dict) or any(k!=v.get('id') for k,v in data.items()): raise StorageError('Ungültige Vereinsprofile.')
            for profile in data.values(): db.save_profile(profile)
            return
    raise StorageError('Unbekannter lokaler Schreibzugriff.')

def save_profile_pdf(profile, data, *, expected):
    """Single profile, compare-and-save, immutable content-addressed PDF."""
    import os
    import tempfile
    from fundspace.platform_support import private_dir, private_file
    key, version = profile['id'], profile['version']
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', key) or hashlib.sha256(data).hexdigest()!=version:
        raise StorageError('Ungültige Profilkennung oder PDF-Version.')
    def write_pdf():
        folder=private_dir(private_dir(ROOT/'profiles')/key)
        target=folder/(version+'.pdf')
        if target.exists() or target.is_symlink():
            private_file(target)
            if target.read_bytes()!=data: raise StorageError('Gespeicherte PDF-Version stimmt nicht überein.')
            return
        fd, tmp=tempfile.mkstemp(dir=folder,suffix='.tmp')
        try:
            with os.fdopen(fd,'wb') as f:
                f.write(data); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,target)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
    store().save_profile(profile,expected=expected,before_commit=write_pdf)


def profile_documents(profile):
    """Expose a previously saved single PDF as one document."""
    if 'documents' in profile:
        return profile['documents']
    return [{'id': profile['version'], 'name': 'Bisheriges Profil.pdf',
             'text': profile.get('text', '')}]


def save_profile_documents(profile, uploads, *, expected):
    """Save new PDFs before activating the corresponding immutable profile version."""
    import os
    import tempfile
    from fundspace.platform_support import private_dir, private_file
    key = profile['id']
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', key):
        raise StorageError('Ungültige Profilkennung.')
    documents = profile['documents']
    if len(documents) > 20 or len({d['id'] for d in documents}) != len(documents):
        raise StorageError('Ungültige Profildokumente.')
    for digest, data in uploads.items():
        if not re.fullmatch(r'[0-9a-f]{64}', digest) or hashlib.sha256(data).hexdigest() != digest:
            raise StorageError('Ungültige PDF-Version.')
    if any(digest not in {d['id'] for d in documents} for digest in uploads):
        raise StorageError('PDF gehört nicht zum Vereinsprofil.')

    def write_pdfs():
        folder = private_dir(private_dir(ROOT/'profiles')/key)
        for digest, data in uploads.items():
            target = folder/(digest+'.pdf')
            if target.exists() or target.is_symlink():
                private_file(target)
                if target.read_bytes() != data:
                    raise StorageError('Gespeicherte PDF-Version stimmt nicht überein.')
                continue
            fd, tmp = tempfile.mkstemp(dir=folder,suffix='.tmp')
            try:
                with os.fdopen(fd,'wb') as f:
                    f.write(data); f.flush(); os.fsync(f.fileno())
                os.replace(tmp,target)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
    store().save_profile(profile,expected=expected,before_commit=write_pdfs)


def profiles():
    return store().profiles()


def parameters(p):
    return store().parameters(_job_id(p))


def save_model_selection(info):
    store().save_setting('ai-model', info)


def new_job(params):
    key=uuid.uuid4().hex
    store().create_research(key,params,{'status':'Konfiguriert','records':{},'outcomes':{},'pending':[],'errors':{},'discovered':[]})
    return ROOT/'researches'/key

def state(p):
    _,s,revision=store().read_research(_job_id(p))
    s['_revision']=revision
    s.setdefault('outcomes',{})
    return s

def _meta(s): return {k:v for k,v in s.items() if k!='_revision'}

def begin_journal(p,s):
    if store().revision(_job_id(p))!=s.get('_revision'): raise StorageError('Arbeitsstand wurde gleichzeitig geändert.')
    # A migrated partial-tail warning remains visible until manual continuation.
    s.pop('journal_warning',None)
    s.setdefault('outcomes',{})

def persist(p,s,changed_key=None):
    db=store(); key=_job_id(p); rev=s['_revision']
    if changed_key is None:
        revision=db.replace_research(key,_meta(s),expected_revision=rev)
    else:
        revision=db.write_increment(key,_meta(s),expected_revision=rev,record_key=changed_key,record=s['records'][changed_key])
    s['_revision']=revision

def checkpoint(p,s):
    s['_revision']=store().write_increment(_job_id(p),_meta(s),expected_revision=s['_revision'])

def commit_result(p,s,town,uri,record,outcome):
    # Stage only affected metadata; in-memory progress advances after COMMIT.
    counters = dict(s.get('counters', {}))
    counters[outcome] = counters.get(outcome, 0) + 1
    progress=dict(s.get('progress',{})); step=dict(progress.get(town,{'done':False,'pending':[],'cursor':''}))
    step.update(cursor=uri,pending=[x for x in step['pending'] if x>uri]); progress[town]=step
    new=dict(s,progress=progress,counters=counters,processed=s.get('processed',0)+1)
    new.setdefault('outcomes',{})
    revision=store().write_increment(_job_id(p),_meta(new),expected_revision=s['_revision'],
        record_key=uri if record is not None else None,record=record,outcome_key=uri,outcome=outcome)
    s.update(progress=progress,counters=counters,processed=new['processed'],_revision=revision)
    s.setdefault('outcomes',{})[uri]=outcome
    if record is not None: s['records'][uri]=record

DEFAULT_MODEL='qwen3:8b'

def selected_model():
    """Separate database setting: Zefix setup must not overwrite model choice."""
    config=load(ROOT/'ai-model.json',{'name':DEFAULT_MODEL,'digest':None})
    if not isinstance(config,dict) or not isinstance(config.get('name'),str) or not config['name'] or (config.get('digest') is not None and (not isinstance(config['digest'],str) or not config['digest'])):
        raise ValueError('Lokale Modellauswahl beschädigt.')
    return {'name':config['name'],'digest':config.get('digest')}

def ai_provider():
    value = store().ai_option('provider', {'provider': 'ollama'})
    return value['provider']


def save_ai_provider(provider):
    store().save_ai_option('provider', {'provider': provider})


def active_model():
    if ai_provider() == 'openai':
        from fundspace.services.openai_api import MODEL
        return {'provider': 'openai', 'name': MODEL, 'digest': None}
    return selected_model()


def profile_text_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()


def assessment_current(record, profile, a, *, model=None):
    if not a: return False
    selected = active_model() if model is None else model
    provider = selected.get('provider', 'ollama')
    if a.get('provider', 'ollama') != provider:
        return False
    if provider == 'openai' and (not profile.get('text')
            or a.get('excerpt_hash') != profile_text_hash(profile['text'])):
        return False
    # Older entries without model metadata were created with the fixed default.
    if a.get('model',DEFAULT_MODEL)!=selected['name'] or a.get('model_digest')!=selected['digest']: return False
    return bool(a and a.get('version')==profile.get('version') and a.get('basis')==basis(record) and a.get('rules')==RULE_VERSION)

def assessment_failure(record, profile, *, model=None):
    failure=record.get('assessment_failures',{}).get(profile['id'],{}) if profile else {}
    return failure if assessment_current(record, profile, failure, model=model) else {}

def assessment(record, profile, *, model=None):
    if not profile: return {'status':'Nicht bewertet','reason':''}
    a=record.get('assessments',{}).get(profile['id'],{})
    failure = assessment_failure(record, profile, model=model)
    if failure:
        return {'status':'Bewertung fehlgeschlagen','reason':'Die KI-Antwort konnte nicht verarbeitet werden. Bitte erneut bewerten.'}
    if a and (not assessment_current(record, profile, a, model=model) or a.get('status') not in STATUSES or not valid_research_needed(a.get('status'),a.get('research_needed'))):
        return {'status':'Bewertung veraltet','reason':'Seit dieser Bewertung hat sich das Profil, das Modell, der Datenstand oder die Bewertungsgrundlage geändert. Die Organisation kann erneut bewertet werden.'}
    if not a and record.get('assessment_failures',{}).get(profile['id']):
        return {'status':'Bewertung veraltet','reason':'Die frühere Bewertung ist für die aktuelle Auswahl nicht mehr gültig. Die Organisation kann erneut bewertet werden.'}
    return a or {'status':'Nicht bewertet','reason':''}

def basis(r): return hashlib.sha256(json.dumps({k:v for k,v in r.items() if k not in ('assessments','assessment_history','assessment_failures')},sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def store_assessment_failure(record,profile,reason,info=None):
    model = info or selected_model()
    record.setdefault('assessment_failures', {})[profile['id']] = {
        'version': profile['version'], 'basis': basis(record), 'rules': RULE_VERSION,
        'date': now(), 'reason': reason, 'model': model['name'], 'model_digest': model.get('digest'),
    }
    if model.get('provider') == 'openai':
        record['assessment_failures'][profile['id']].update(
            provider='openai', excerpt_hash=profile_text_hash(profile['text']))

def store_assessment(record, profile, result):
    """Retain previous results, including old PDF versions, without changing evidence hash."""
    if not assessment_current(record,profile,result) or result.get('status') not in STATUSES or not valid_research_needed(result.get('status'),result.get('research_needed')):
        raise ValueError('Bewertungsgrundlage hat sich geändert.')
    assessments=record.setdefault('assessments',{})
    previous=assessments.get(profile['id'])
    if previous:
        record.setdefault('assessment_history',{}).setdefault(profile['id'],[]).append(previous)
    assessments[profile['id']]=result
    record.get('assessment_failures',{}).pop(profile['id'],None)

def display_reason(a):
    reason=a.get('reason','')
    needed=a.get('research_needed')
    return reason + ('\nAbklärung: '+needed if a.get('status')=='Weitere Abklärung erforderlich' and needed else '')


def rows(s, profile=None, *, model=None):
    if profile and model is None:
        model = active_model()
    out=[]
    for r in s['records'].values():
        a = assessment(r, profile, model=model)
        out.append([r.get('name',''),r.get('form',''),r.get('town',''),r.get('purpose',''),a['status'],display_reason(a)])
    order={label:i for i,label in enumerate(STATUS_ORDER)}
    return sorted(out,key=lambda r:(order.get(r[4],len(order)),str(r[0]).casefold()))

def export(p, profile=None, snapshot=None, *, model=None, prepared_rows=None):
    from fundspace.services.excel_export import build
    return build(p, profile, snapshot, model=model, prepared_rows=prepared_rows)


def manual(p,name,form,town,purpose,source):
    s=state(p); k='manual:'+uuid.uuid4().hex; s['records'][k]={'name':name,'form':form,'town':town,'purpose':purpose,'source':'Manuell: '+source,'date':now()}; persist(p,s,k)
