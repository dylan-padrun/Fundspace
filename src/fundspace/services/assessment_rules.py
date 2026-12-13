"""Minimal, profile-independent local decisions; no branch keyword lists."""
import re
import unicodedata

RULE_VERSION = 'fundraising-qualitative-v3'
STATUS_CODES = {'suitable': 'Geeignet', 'needs_review': 'Weitere Abklärung erforderlich', 'unsuitable': 'Nicht geeignet'}
STATUSES = tuple(STATUS_CODES.values())
TECHNICAL_STATUSES = ('Nicht bewertet', 'Bewertung fehlgeschlagen', 'Bewertung veraltet')
STATUS_ORDER = (*STATUSES, *TECHNICAL_STATUSES)


def valid_research_needed(status, value):
    if status == 'Weitere Abklärung erforderlich':
        return (isinstance(value, str) and bool(value.strip()) and len(value.strip()) <= 240
                and len(set(re.findall(r'[^\W\d_]', value.casefold()))) >= 3
                and normal(value).strip('?!') not in {'prüfen', 'abklären', 'offen', 'unbekannt', 'todo', 'tbd', 'keine angabe'}
                and not re.search(r'[\r\n\u2028\u2029]|https?://', value, re.I))
    return value is None


def normal(text):
    return ' '.join(unicodedata.normalize('NFC', text).split()).casefold().rstrip('.').strip()


def exclusion(purpose, text):
    """Only an explicit profile line matching the complete declared purpose.

    Substrings, negations, alternate purposes and broad ethical rules require
    contextual interpretation by the model, not a branch-specific shortcut.
    """
    for line in text.splitlines():
        match = re.fullmatch(r'\s*Ausschluss:\s*(.{4,160})\s*', line, re.I)
        if match and normal(purpose) and normal(purpose) == normal(match.group(1)):
            return ('Nicht geeignet', 'Der vollständige Organisationszweck entspricht einer ausdrücklich ausgeschlossenen Tätigkeit des Vereins.')
    return None
