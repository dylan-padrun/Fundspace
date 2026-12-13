import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None

from fundspace.services import ai
from fundspace.storage import core
from fundspace.storage.migration import migrate


@unittest.skipUnless(AppTest, 'Streamlit fehlt')
class ProfileCards(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = patch.object(core, 'ROOT', Path(directory.name))
        root.start()
        self.addCleanup(root.stop)
        migrate(core.ROOT)
        self.app = AppTest.from_string('from fundspace.ui.ui_profiles import render\nrender()', default_timeout=15)
        self.app.run()
        self.click('Vereinsprofil anlegen')

    def click(self, label):
        next(button for button in self.app.button if button.label == label).click().run()
        self.assertFalse(self.app.exception)

    def upload(self, data, label):
        self.app.file_uploader[0].set_value(('test.pdf', data, 'application/pdf'))
        with patch.object(ai, 'pdf_text', return_value='**Test**'):
            self.click(label)

    def create(self):
        self.app.text_input[0].set_value('Testverein')
        self.upload(b'first', 'Vereinsprofil speichern')
        self.assertTrue(self.app.success)
        self.assertEqual(self.app.text[0].value, '**Test**')
        self.click('Profil bearbeiten')
        self.assertEqual(self.app.text_input[0].value, 'Testverein')
        self.assertTrue(self.app.warning)
        return next(iter(core.profiles().values()))

    def test_replace(self):
        original = self.create()
        self.upload(b'second', 'Änderungen speichern')
        self.assertEqual(list(core.profiles()), [original['id']])
        self.assertNotEqual(core.profiles()[original['id']]['version'], original['version'])

    def test_cancel_and_missing_input(self):
        self.click('Vereinsprofil speichern')
        self.assertTrue(self.app.error)
        self.click('Abbrechen')
        self.assertFalse(core.profiles())

    def test_concurrent_edit(self):
        original = self.create()
        core.store().save_profile(dict(original, name='Anderer Name'), expected=original)
        self.upload(b'second', 'Änderungen speichern')
        self.assertTrue(self.app.error)
        self.assertEqual(core.profiles()[original['id']]['name'], 'Anderer Name')
