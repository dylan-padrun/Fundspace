"""Pure analysis selection and status helpers; no network or UI dependencies."""
from fundspace.storage import core
from fundspace.services.views import research

MODES = ('Alle Organisationen', 'Nur unbewertete Organisationen',
         'Nur veraltete Bewertungen', 'Nur fehlgeschlagene Bewertungen')


def keys(snapshot, profile, mode):
    if mode not in MODES:
        raise ValueError('Unbekannter Bewertungsumfang')
    if mode == MODES[3]:
        model = core.active_model()
        return [k for k,r in snapshot['records'].items() if core.assessment_failure(r, profile, model=model)]
    return research.assessment_keys(snapshot,profile,mode==MODES[1],stale_only=mode==MODES[2])


def counts(snapshot, profile):
    labels={'Geeignet':'suitable','Weitere Abklärung erforderlich':'review',
            'Nicht geeignet':'excluded','Nicht bewertet':'unrated','Bewertung veraltet':'stale','Bewertung fehlgeschlagen':'failed'}
    model = core.active_model()
    result=dict.fromkeys(labels.values(),0)
    for r in snapshot['records'].values():
        result[labels[core.assessment(r, profile, model=model)['status']]]+=1
    return result


def selection(draft):
    """Bind a run to its exact job, profile version and scope."""
    return tuple(draft.get(k) for k in ('job', 'profile', 'version', 'mode', 'model'))
