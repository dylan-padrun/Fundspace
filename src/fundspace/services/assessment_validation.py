"""Validate structured answers without invoking a model or accessing storage."""
import re
from fundspace.services import assessment_rules as rules


class AIError(ValueError):
    """System-wide controlled error; stop the run."""

class RecordAIError(AIError):
    """Single-record failure; may be retried or skipped."""


def _outcome(status, reason, research_needed=None):
    return {'status':status,'reason':reason,'research_needed':research_needed}


def validate(answer):
    if not isinstance(answer,dict) or set(answer) != {'status','reason','research_needed'}:
        raise RecordAIError('Erwartet werden Status, Begründung und research_needed.')
    status,reason,needed=answer['status'],answer['reason'],answer['research_needed']
    if not isinstance(status,str) or status not in rules.STATUS_CODES:
        raise RecordAIError('Ungültige fachliche Bewertungskategorie.')
    if not isinstance(reason,str) or not reason.strip() or len(reason.strip())>320 or not re.search(r'[^\W\d_]',reason):
        raise RecordAIError('Begründung fehlt oder ist zu lang (maximal 320 Zeichen).')
    if status=='needs_review':
        if not rules.valid_research_needed(rules.STATUS_CODES[status],needed):
            raise RecordAIError('Bei weiterer Abklärung ist eine konkrete kurze Prüfhandlung erforderlich.')
        needed=needed.strip()
    elif needed is not None:
        raise RecordAIError('research_needed muss ausserhalb einer weiteren Abklärung null sein.')
    reason=reason.strip()
    if re.search(r'[\r\n\u2028\u2029]|^\s*(?:[-*•]|\d+[.)]\s)|(?:^|\s)(?:Beleg|Quelle|Zitat|Score|Punkte|Einzelkriterien)\s*:|[«»]|https?://',reason,re.I):
        raise RecordAIError('Begründung muss Fliesstext ohne Belegliste oder Zitate sein.')
    # Ignore common German abbreviations and decimal points. This is a pragmatic
    # sentence-count guard, not a linguistic or semantic proof.
    countable=re.sub(r'\b(?:z\.\s*B\.|d\.\s*h\.|u\.\s*a\.|bzw\.|etc\.|ggf\.|ca\.|Dr\.|Nr\.|AG\.)',lambda m:m.group().replace('.',''),reason,flags=re.I)
    countable=re.sub(r'(?<=\d)\.(?=\d)','',countable)
    sentences=[x for x in re.split(r'[.!?]+(?:\s+|(?=[A-ZÄÖÜ])|$)',countable) if x.strip()]
    if len(sentences)>2:
        raise RecordAIError('Begründung darf höchstens zwei Sätze enthalten.')
    if not re.search(r'[.!?]$',reason): reason+='.'
    if len(reason)>320: raise RecordAIError('Begründung ist zu lang.')
    return _outcome(rules.STATUS_CODES[status],reason,needed)
