"""Explicit OpenAI requests for Fundspace's optional provider."""
import json

import requests

from fundspace import platform_support
from fundspace.services.assessment_validation import AIError, RecordAIError

MODEL = 'gpt-5.4-mini-2026-03-17'
MAX_RECORDS = 10
BASE_URL = 'https://api.openai.com/v1/'


def _request(method, path, key, **kwargs):
    try:
        with requests.Session() as session:
            session.trust_env = False
            response = session.request(
                method, BASE_URL + path, headers={'Authorization': f'Bearer {key}'},
                allow_redirects=False, timeout=(5, 90), **kwargs)
    except requests.RequestException:
        raise AIError('OpenAI ist nicht erreichbar oder hat nicht rechtzeitig geantwortet.') from None

    status = response.status_code
    if status in (401, 403):
        raise AIError('OpenAI verweigert den Zugriff. Prüfe den API-Schlüssel und die Projektberechtigungen.')
    if status == 429:
        raise AIError('OpenAI meldet ein Nutzungslimit. Prüfe das Guthaben und die Limits deines API-Projekts.')
    if status == 404:
        raise AIError('Das Fundspace-Modell ist für dieses OpenAI-Projekt nicht verfügbar.')
    if status != 200:
        raise AIError('OpenAI konnte die Anfrage nicht ausführen. Gespeicherte Bewertungen bleiben erhalten.')
    try:
        return response.json()
    except ValueError:
        raise AIError('OpenAI hat eine ungültige Antwort geliefert.') from None


def check_connection():
    key = platform_support.openai_key()
    data = _request('GET', 'models/' + MODEL, key)
    if not isinstance(data, dict) or data.get('id') != MODEL:
        raise AIError('OpenAI hat den Modellzugriff nicht bestätigt.')


def generate(payload, key, instructions, schema):
    data = _request('POST', 'responses', key, json={
        'model': MODEL,
        'instructions': instructions,
        'input': payload,
        'store': False,
        'max_output_tokens': 512,
        'text': {'format': {'type': 'json_schema', 'name': 'fundspace_assessment',
                            'strict': True, 'schema': schema}},
    })
    if not isinstance(data, dict) or data.get('model') != MODEL:
        raise AIError('OpenAI hat die erwartete Modellversion nicht bestätigt.')
    if data.get('status') != 'completed':
        raise RecordAIError('OpenAI hat die Bewertung nicht vollständig geliefert.')
    try:
        content = [part for item in data['output'] if item['type'] == 'message'
                   for part in item['content']]
        if len(content) == 1 and content[0].get('type') == 'output_text':
            return json.loads(content[0]['text'])
    except (KeyError, TypeError, ValueError, AttributeError):
        pass
    raise RecordAIError('OpenAI hat keine auswertbare Bewertung geliefert.')
