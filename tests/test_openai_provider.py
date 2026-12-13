"""OpenAI provider regression tests with synthetic responses and isolated SQLite."""
import json
from types import SimpleNamespace

import pytest
import requests

from fundspace import platform_support
from fundspace.services import ai, openai_api
from fundspace.storage import core


def setup_cloud(monkeypatch):
    profile = {'id': 'p', 'version': 'v1', 'name': 'Testverein', 'text': 'Kulturauftrag aus dem Vereins-PDF'}
    core.save(core.ROOT/'profiles.json', {'p': profile})
    core.save_ai_provider('openai')
    monkeypatch.setattr(platform_support, 'openai_key', lambda: 'sk-synthetic')
    job = core.new_job({'manual': True})
    core.manual(job, 'Test AG', 'AG', 'Testort', 'Kulturförderung', 'Synthetisch')
    state = core.state(job)
    return job, state, profile


def test_openai_batch_minimises_input_and_tracks_provenance(monkeypatch):
    job, state, profile = setup_cloud(monkeypatch)
    key = next(iter(state['records']))
    core.store().save_ai_option('profile:p', {'version': 'v1', 'text': 'Alter Auszug'})
    state['records'][key].update(notes=['Private Notiz'], raw={'internal': 'Private Rohdaten'})
    core.persist(job, state)
    calls = []

    def respond(method, path, key, **kwargs):
        assert key == 'sk-synthetic'
        calls.append(kwargs['json'])
        return {'model': openai_api.MODEL, 'status': 'completed', 'output': [
            {'type': 'message', 'content': [{'type': 'output_text', 'text': json.dumps({
                'status': 'suitable', 'reason': 'Kulturförderung passt zum Vereinsauftrag.',
                'research_needed': None,
            })}]}
        ]}

    monkeypatch.setattr(openai_api, '_request', respond)
    assert ai.run_batch(job, core.state(job), [key], profile, core.active_model()) == 0
    assert len(calls) == 1
    assert calls[0]['store'] is False
    assert calls[0]['text']['format']['strict'] is True
    assert json.loads(calls[0]['input']) == {
        'verein': 'Kulturauftrag aus dem Vereins-PDF',
        'organisation': {'name': 'Test AG', 'form': 'AG', 'town': 'Testort', 'purpose': 'Kulturförderung'},
    }
    record = core.state(job)['records'][key]
    result = core.assessment(record, profile)
    assert result['provider'] == 'openai'
    assert result['model'] == openai_api.MODEL
    assert result['status'] == 'Geeignet'
    assert core.assessment(record, dict(profile, text='Anderer Text'))['status'] == 'Bewertung veraltet'
    assert result['excerpt_hash'] == core.profile_text_hash(profile['text'])
    assert core.assessment(record, dict(profile, version='v2'))['status'] == 'Bewertung veraltet'
    core.save_ai_provider('ollama')
    assert core.assessment(record, profile)['status'] == 'Bewertung veraltet'


def test_batch_rejects_changed_profile_and_oversized_run(monkeypatch):
    job, state, profile = setup_cloud(monkeypatch)
    key = next(iter(state['records']))
    monkeypatch.setattr(openai_api, 'generate', lambda *args: pytest.fail('No API traffic expected'))
    with pytest.raises(ai.AIError):
        ai.run_batch(job, state, [key] * (openai_api.MAX_RECORDS + 1), profile, core.active_model())
    core.save(core.ROOT/'profiles.json', {'p': dict(profile, version='v2', text='Geänderter PDF-Text')})
    with pytest.raises(ai.AIError):
        ai.run_batch(job, state, [key], profile, core.active_model())


def test_rate_limit_stops_without_retry_or_payload_in_error(monkeypatch):
    job, state, profile = setup_cloud(monkeypatch)
    keys = list(state['records'])
    calls = []

    def request(session, method, url, **kwargs):
        calls.append(url)
        assert kwargs['allow_redirects'] is False
        return SimpleNamespace(status_code=429)

    monkeypatch.setattr(requests.Session, 'request', request)
    with pytest.raises(ai.AIError, match='Nutzungslimit'):
        ai.run_batch(job, state, keys, profile, core.active_model())
    assert calls == [openai_api.BASE_URL + 'responses']
    assert core.state(job) == state


def test_key_is_isolated_from_zefix(monkeypatch):
    entries = {(platform_support.SERVICE, 'user'): 'existing'}

    class Backend:
        def set_password(self, service, user, password):
            entries[service, user] = password

        def get_password(self, service, user):
            return entries.get((service, user))

        def delete_password(self, service, user):
            del entries[service, user]

    monkeypatch.setattr(platform_support, 'credential_backend', Backend)
    platform_support.save_openai_key('sk-synthetic')
    assert platform_support.openai_key() == 'sk-synthetic'
    platform_support.remove_openai_key()
    assert entries == {(platform_support.SERVICE, 'user'): 'existing'}
