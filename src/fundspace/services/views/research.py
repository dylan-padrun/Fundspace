"""Pure research presentation helpers shared by the API and tests."""
from datetime import datetime
from fundspace.storage import core

def title_and_date(params, fallback_date):
    towns=', '.join(t['name'] for t in params.get('towns',[])) or 'Manuelle Liste'
    date=params.get('created_at') or fallback_date
    try: date=datetime.fromisoformat(date).astimezone().strftime('%d.%m.%Y %H:%M')
    except (ValueError, TypeError): date='Datum unbekannt'
    return towns, date


def label(params, state, fallback_date):
    towns, date = title_and_date(params, fallback_date)
    return f"{towns} · {date} · {len(state.get('records',{}))} Organisationen"

def assessment_keys(state, profile, only_unrated, stale_only=False):
    model = core.active_model() if stale_only or only_unrated else None
    if stale_only:
        return [k for k,r in state['records'].items() if core.assessment(r, profile, model=model)['status']=='Bewertung veraltet']
    return [k for k,r in state['records'].items() if not only_unrated or core.assessment(r, profile, model=model)['status']=='Nicht bewertet']

def effective_status(state, active):
    status=state['status']
    if status=='Läuft' and not active: return 'Unterbrochen'
    return {'Limit erreicht':'Downloadlimit erreicht'}.get(status,status)
