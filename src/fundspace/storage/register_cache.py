"""Short-lived public register data only; no user notes, scores or REST responses."""
from datetime import datetime, timezone, timedelta
from fundspace.storage import core
from fundspace.services import sources

MAX_AGE = timedelta(hours=24)
FIELDS = ('ehraid','legalSeatId','legalForm','name','purpose','uid','status','source','uri')

def path(uri):
    if not sources.valid_uri(uri): raise sources.IdentityError('Ungültige Registerkennung.')
    return core.ROOT/'cache'/'register-v1'/(uri.rsplit('/',1)[-1]+'.json')

def get(uri):
    try:
        path(uri)  # validate the register identity before local access
        cached=core.store().cached(uri)
        if cached is None: return None
        entry={'raw':cached[0],'date':cached[1]}
        age=datetime.now(timezone.utc)-datetime.fromisoformat(entry['date'])
        raw=entry['raw']
        if not timedelta(0)<=age<MAX_AGE or raw.get('uri')!=uri or raw.get('source')!='LINDAS': return None
        return raw,entry['date']
    except (OSError,ValueError,KeyError,TypeError,AttributeError): return None

def put(uri,raw,date):
    if raw.get('source')!='LINDAS' or raw.get('uri')!=uri: return
    path(uri)
    core.store().save_cache(uri,raw,date)
