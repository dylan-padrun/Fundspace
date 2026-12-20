"""Manually started, bounded public-data import. No regional REST detail calls."""
import threading
import requests
from fundspace.storage import core, register_cache
from fundspace.services import sources, request_control
LOCK=threading.Lock()


def run(p,auth,stop,delay=None, *, on_storage_error=None):
    # delay retained for compatibility; only the central gate controls actual HTTP.
    with request_control.cancellable(stop):
        try:
            return _run(p, auth, stop)
        except (OSError, ValueError, core.sqlite3.Error):
            if on_storage_error is None:
                raise
            on_storage_error()

def _run(p,auth,stop):
    if not LOCK.acquire(blocking=False): return
    s=None; config_token=None
    try:
        s=core.state(p); params=core.parameters(p); cap=params.get('limit')
        config_token=request_control.CONFIG.set(request_control.validated(params.get('request_config',request_control.DEFAULT)))
        if not isinstance(cap,int) or isinstance(cap,bool) or cap<1: raise sources.DataError('Bitte eine neue Recherche mit Downloadlimit vorbereiten.')
        if s['status'] in ('Abgeschlossen','Limit erreicht'): return
        if s.get('retry_until'):
            from datetime import datetime,timezone
            if datetime.now(timezone.utc)<datetime.fromisoformat(s['retry_until']):
                raise request_control.Cooldown(datetime.fromisoformat(s['retry_until']).timestamp())
            s.pop('retry_until',None)
        forms={f['uid']:f for f in params['forms']}; filters=None if params.get('all_forms') else params['forms']
        selected_towns={sources.town_code(t['bfsId']):t for t in params['towns']}
        core.begin_journal(p,s)
        def finish(status):
            s['status']=status; s.pop('error',None); core.checkpoint(p,s)
        def capped(): return s.get('processed',0)>=cap
        def halted():
            if stop.is_set(): finish('Pausiert'); return True
            if capped(): finish('Limit erreicht'); return True
            return False
        s['status']='Läuft'; s.pop('error',None); core.checkpoint(p,s)
        for town in params['towns']:
            k=str(town['bfsId']); progress=s.setdefault('progress',{}).setdefault(k,{'cursor':'','done':False,'pending':[]})
            while not progress['done']:
                if halted(): return
                if not progress['pending']:
                    batch=sources.candidates(town,progress['cursor'],limit=min(200,cap-s.get('processed',0)),forms=filters)
                    if not batch:
                        progress['done']=True; core.checkpoint(p,s); break
                    if any(not sources.valid_uri(u) or u<=progress['cursor'] for u in batch): raise sources.IdentityError('Ungültige Seitennavigation.')
                    progress['pending']=sorted(set(batch)); core.checkpoint(p,s)
                while progress['pending']:
                    if halted(): return
                    uri=progress['pending'][0]
                    if not sources.valid_uri(uri): raise sources.IdentityError('Ungültige Registerkennung.')
                    if uri in s['outcomes'] or uri in s['records']:
                        progress['cursor']=uri; progress['pending'].pop(0); continue
                    cached=register_cache.get(uri); network=True
                    record=None; outcome='missing'
                    try:
                        if cached:
                            raw,date=cached
                            # Recheck selected seat and form before reuse. If mismatched, fetch current public data.
                            try: record=sources.normalize(raw,town,uri,forms if filters is not None else None, catalog=forms)
                            except (sources.DataError,sources.IdentityError): record=None
                            if record is not None:
                                record['date']=date; record['reused_at']=core.now(); outcome='reused'; network=False
                        if network:
                            raw=sources.public_detail(uri)
                            # A move within the selected area still matches the overall search.
                            actual_town=selected_towns.get(sources.town_code(raw.get('legalSeatId')),town) if raw else town
                            record=sources.normalize(raw,actual_town,uri,forms if filters is not None else None, catalog=forms)
                            if record is not None:
                                outcome='downloaded'; register_cache.put(uri,raw,record['date'])
                            else: outcome='missing' if raw is None else 'not_matching'
                    except sources.DataError:
                        record=None; outcome='review'
                    # Identity contradictions are intentionally not swallowed; do not advance the cursor.
                    core.commit_result(p,s,k,uri,record,outcome)
                    progress=s['progress'][k]
                core.checkpoint(p,s)
        finish('Abgeschlossen')
    except Exception as e:
        # Reload durable state in case a write was interrupted. Never leak upstream payloads or credentials.
        s = core.state(p)
        code=getattr(getattr(e,'response',None),'status_code',None)
        s['status']='Pausiert' if code in (429,503) or isinstance(e,(request_control.Paused,request_control.Cooldown,request_control.Busy)) else 'Unterbrochen'
        if isinstance(e,request_control.Paused): s.pop('error',None)
        elif isinstance(e,request_control.Busy): s['error']='Eine andere Registeranfrage läuft. Bitte später manuell fortsetzen.'
        elif isinstance(e,request_control.Cooldown):
            from datetime import datetime,timezone
            s['retry_until']=datetime.fromtimestamp(e.until,timezone.utc).isoformat()
            s['error']='Der Registerdienst ist ausgelastet. Beachte die Wartezeit des Anbieters und setze später manuell fort.'
        elif code in (429,503):
            s['error']='Der Registerdienst ist ausgelastet. Beachte die Wartezeit des Anbieters und setze später manuell fort.'
            from datetime import datetime,timezone
            deadline=max(request_control.blocked_until(),request_control.retry_deadline(getattr(e.response,'headers',{}).get('Retry-After',''),datetime.now(timezone.utc).timestamp()))
            if deadline: s['retry_until']=datetime.fromtimestamp(deadline,timezone.utc).isoformat()
        elif isinstance(e,sources.IdentityError): s['error']='Ein Registereintrag konnte nicht eindeutig zugeordnet werden und wurde nicht gespeichert. Die bisherigen Ergebnisse bleiben erhalten.'
        elif isinstance(e,(requests.ConnectionError,requests.Timeout,ConnectionError)): s['error']='Fundspace konnte den Registerdienst nicht erreichen. Du kannst den Abruf später fortsetzen.'
        elif code in (401,403): s['error']='Der Registerdienst verweigert den Zugriff. Bitte Einstellungen und Datenquelle prüfen.'
        elif isinstance(e,(OSError, core.sqlite3.Error, core.StorageError)): s['error']='Lokaler Schreibfehler. Bitte freien Speicherplatz und Schreibrechte prüfen.'
        else: s['error']='Der Registerabruf wurde unterbrochen. Du kannst den Abruf fortsetzen. Die bisherigen Ergebnisse bleiben erhalten.'
        core.checkpoint(p, s)
    finally:
        if config_token is not None: request_control.CONFIG.reset(config_token)
        LOCK.release()


def safe_error(message):
    previous_messages = {
        'Widersprüchliche Registerkennung. Der offene Eintrag wurde nicht gespeichert. Bitte die Registerzuordnung prüfen.':
            'Ein Registereintrag konnte nicht eindeutig zugeordnet werden und wurde nicht gespeichert. Die bisherigen Ergebnisse bleiben erhalten.',
        'Internetverbindung unterbrochen oder Registerdienst nicht erreichbar. Bitte später manuell fortsetzen.':
            'Fundspace konnte den Registerdienst nicht erreichen. Du kannst den Abruf später fortsetzen.',
        'Registerabruf fehlgeschlagen. Der offene Schritt wird beim manuellen Fortsetzen erneut versucht.':
            'Der Registerabruf wurde unterbrochen. Du kannst den Abruf fortsetzen. Die bisherigen Ergebnisse bleiben erhalten.',
    }
    if isinstance(message, str) and message in previous_messages:
        return previous_messages[message]
    allowed=(
        'Der Registerdienst ist ausgelastet. Beachte die Wartezeit des Anbieters und setze später manuell fort.',
        'Eine andere Registeranfrage läuft. Bitte später manuell fortsetzen.',
        'Ein Registereintrag konnte nicht eindeutig zugeordnet werden und wurde nicht gespeichert. Die bisherigen Ergebnisse bleiben erhalten.',
        'Fundspace konnte den Registerdienst nicht erreichen. Du kannst den Abruf später fortsetzen.',
        'Der Registerdienst verweigert den Zugriff. Bitte Einstellungen und Datenquelle prüfen.',
        'Lokaler Schreibfehler. Bitte freien Speicherplatz und Schreibrechte prüfen.',
        'Der Registerabruf wurde unterbrochen. Du kannst den Abruf fortsetzen. Die bisherigen Ergebnisse bleiben erhalten.'
    )
    return message if message in allowed else 'Der Registerabruf wurde unterbrochen. Deine bisherigen Ergebnisse bleiben erhalten. Öffne die Recherche und versuche, den Abruf fortzusetzen.'
