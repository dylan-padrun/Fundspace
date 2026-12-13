import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import requests
from fundspace.services import ai, openai_api
from fundspace.storage import core
from fundspace.storage.migration import migrate
from fundspace import platform_support

try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None


@unittest.skipUnless(AppTest, 'Streamlit fehlt')
class AssessmentPreview(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.replace(core, 'ROOT', Path(folder.name))
        # Table rendering is independent of preview and requires native PyArrow.
        import streamlit as st
        self.replace(st, 'dataframe', return_value=None)
        self.replace(requests.Session, 'send', side_effect=AssertionError('HTTP blocked'))
        migrate(core.ROOT)
        self.job = core.new_job({'manual': True})
        core.manual(self.job, 'Beispiel', 'Verein', 'Ort', 'Kultur', 'Privatquelle')
        self.profile = dict(id='p', name='Testverein', version='v1', text='**Kultur**')
        core.save(core.ROOT/'profiles.json', {'p': self.profile})
        core.save_ai_provider('openai')
        self.replace(platform_support, 'openai_key', return_value='synthetic')
        self.generate = self.replace(openai_api, 'generate', return_value={
            'status': 'suitable', 'reason': 'Kultur passt.', 'research_needed': None})
        self.app = AppTest.from_string('from fundspace.ui.ui_assessment import render\nrender()', default_timeout=30)

    def replace(self, obj, name, *args, **kwargs):
        substitute = patch.object(obj, name, *args, **kwargs)
        self.addCleanup(substitute.stop)
        return substitute.start()

    def select(self):
        self.app.run()
        self.assertFalse(self.app.exception)
        self.app.selectbox(key='analysis_choose_job').set_value(str(self.job)).run()
        self.app.selectbox(key='analysis_choose_profile').set_value('p').run()
        self.assertFalse(self.app.exception)
        self.generate.assert_not_called()

    def test_preview_matches_manual_run(self):
        self.select()
        app = self.app
        self.assertEqual(app.text[0].value, self.profile['text'])
        self.assertNotIn('Privatquelle', app.text[1].value)
        preview = app.text[1].value
        app.button(key='analysis_start').click().run()
        self.assertFalse(app.exception)
        self.generate.assert_called_once()
        payload = json.loads(self.generate.call_args.args[0])
        self.assertEqual(payload['verein'], self.profile['text'])
        for value in payload['organisation'].values():
            self.assertIn(value, preview)
        app.run()
        self.generate.assert_called_once()
        self.assertTrue(app.button(key='analysis_start').disabled)

    def test_local_skips_and_invalid_length(self):
        self.assertEqual(ai.openai_preview([{'purpose': ''}, {'purpose': 'a'*17000}], 'Kultur'), [])
        self.assertEqual(ai.openai_preview([{'purpose': 'Sport'}], 'Ausschluss: Sport'), [])
        self.assertRaises(ai.AIError, ai.openai_preview, [], '')

    def test_local_provider(self):
        core.save_ai_provider('ollama')
        self.select()
        self.assertFalse(self.app.expander)
        self.assertEqual(self.app.button(key='analysis_start').label, 'Bewertung starten')

    def test_limit(self):
        for index in range(11):
            core.manual(self.job, f'Test {index}', 'Verein', 'Ort', 'Kultur', 'Quelle')
        self.select()
        self.assertEqual(len(self.app.text), 1 + openai_api.MAX_RECORDS)

    def test_changed_profile_requires_new_start(self):
        self.select()
        core.store().save_profile(dict(self.profile, version='v2', text='Neuer Text'))
        self.app.button(key='analysis_start').click().run()
        self.assertFalse(self.app.exception)
        self.generate.assert_not_called()
        self.assertEqual(self.app.text[0].value, 'Neuer Text')
