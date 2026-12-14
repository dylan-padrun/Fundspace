"""Serve synthetic Fundspace data for the optional Playwright browser QA."""
import hashlib
import tempfile
from pathlib import Path

import uvicorn
import requests

from fundspace.storage import core
from fundspace.storage.migration import migrate

DATA = Path(tempfile.mkdtemp(prefix='fundspace-browser-qa-'))
core.ROOT = DATA
migrate(DATA)


def block_network(*args, **kwargs):
    raise RuntimeError('Network access is disabled in the synthetic browser QA server.')


requests.sessions.Session.send = block_network
core.save(DATA / 'catalogs.json', {
    'towns': [{'bfsId': 1, 'name': 'Thun', 'canton': 'BE'}],
    'forms': [{'uid': 'verein', 'name': {'de': 'Verein'}}],
    'date': core.now(),
})
core.save_ai_provider('ollama')
core.save_model_selection({'name': 'synthetic:one', 'digest': 'digest-one'})
job = core.new_job({
    'manual': False,
    'towns': [{'bfsId': 1, 'name': 'Thun', 'canton': 'BE'}],
    'forms': [{'uid': 'verein', 'name': {'de': 'Verein'}}],
    'created_at': core.now(), 'limit': 1, 'estimated_total': 1,
    'request_config': {'mode': 'gentle', 'custom_seconds': 10},
})
core.manual(job, 'Synthetischer Verein', 'Verein', 'Thun',
            'Kulturprojekte und Jugendbildung', 'Offline-Test')
profile = {
    'id': 'synthetic-profile', 'name': 'Synthetischer Förderverein',
    'version': hashlib.sha256(b'synthetic pdf').hexdigest(),
    'text': 'Wir fördern Kulturprojekte und Jugendbildung in der Region.',
}
core.store().save_profile(profile)

from fundspace import platform_support
from fundspace.api_server import app
from fundspace.services import ai, importer

platform_support.require_windows = lambda: None
platform_support.openai_key_saved = lambda: True
platform_support.openai_key = lambda: 'synthetic-key'
platform_support.save_openai_key = lambda value: None
platform_support.remove_openai_key = lambda: None

MODELS = [
    {'name': 'synthetic:one', 'digest': 'digest-one'},
    {'name': 'synthetic:two', 'digest': 'digest-two'},
]
ai.available_models = lambda: MODELS


def save_model(name):
    model = next(model for model in MODELS if model['name'] == name)
    core.save_model_selection(model)
    return model


ai.save_model = save_model
ai.model_info = lambda model=None, **kwargs: core.selected_model()


def run_batch(path, snapshot, keys, selected_profile, info, progress):
    for index, key in enumerate(keys, 1):
        record = snapshot['records'][key]
        result = {
            'status': 'Geeignet', 'reason': 'Synthetische Offlinebewertung.',
            'research_needed': None, 'version': selected_profile['version'],
            'basis': core.basis(record), 'rules': core.RULE_VERSION,
            'model': info['name'], 'model_digest': info.get('digest'),
            'date': core.now(),
        }
        if info.get('provider') == 'openai':
            result.update(provider='openai', excerpt_hash=core.profile_text_hash(selected_profile['text']))
        core.store_assessment(record, selected_profile, result)
        progress(index, len(keys))
    core.persist(path, snapshot)
    return 0


ai.run_batch = run_batch
import_calls = 0


def fake_import(path, _unused, stop, on_storage_error=None):
    global import_calls
    import_calls += 1
    state = core.state(path)
    if import_calls == 1:
        state['status'] = 'Läuft'
        core.checkpoint(path, state)
        while not stop.wait(0.05):
            pass
        state = core.state(path)
        state['status'] = 'Pausiert'
        core.checkpoint(path, state)
        return
    state['status'] = 'Abgeschlossen'
    core.checkpoint(path, state)


importer.run = fake_import

if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8765, log_level='error')
