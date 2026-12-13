import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import requests
from fundspace.storage import core
from fundspace.storage.migration import migrate

try:
    import streamlit as st
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None


@unittest.skipUnless(AppTest, 'Streamlit fehlt')
class ResearchOverview(unittest.TestCase):
    def setUp(self):
        from fundspace import platform_support
        self.replace(platform_support, 'require_windows', lambda: None)
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.replace(core, 'ROOT', Path(folder.name))
        self.replace(requests.Session, 'send', side_effect=AssertionError('HTTP blocked'))
        self.replace(st, 'dataframe', return_value=None)
        migrate(core.ROOT)
        self.app = AppTest.from_string('from fundspace.ui.ui_results import render\nrender()', default_timeout=30)

    def replace(self, obj, name, *args, **kwargs):
        substitute = patch.object(obj, name, *args, **kwargs)
        self.addCleanup(substitute.stop)
        return substitute.start()

    def job(self, town, status):
        path = core.new_job({'towns': [{'name': town}], 'limit': 4})
        state = core.state(path)
        state['status'] = status
        core.persist(path, state)
        return path

    def test_search_open_and_back(self):
        self.job('Bern', 'Pausiert')
        path = self.job('Zürich', 'Abgeschlossen')
        core.manual(path, 'Beispiel', 'Verein', 'Ort', 'Kultur', 'Quelle')
        export = self.replace(core, 'export', wraps=core.export)
        app = self.app.run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 2)
        app.text_input(key='research_search').set_value('ZÜR').run()
        self.assertEqual([m.value for m in app.metric], ['1'])
        app.selectbox(key='research_status').select('Pausiert').run()
        self.assertFalse(app.metric)
        app.selectbox(key='research_status').select('Abgeschlossen').run()
        export.assert_not_called()
        app.button(key='open_research_'+path.name).click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state['selected_job'], str(path))
        self.assertEqual(len(app.get('download_button')), 1)
        export.assert_called_once()
        from io import BytesIO
        from openpyxl import load_workbook
        workbook = load_workbook(BytesIO(app.session_state['fs_export_snapshot'][1]))
        self.assertEqual(workbook.active['A2'].value, 'Beispiel')
        workbook.close()
        app.button(key='results_back').click().run()
        self.assertEqual(app.text_input(key='research_search').value, 'ZÜR')
        self.assertEqual(app.selectbox(key='research_status').value, 'Abgeschlossen')

    def test_empty(self):
        app = self.app.run()
        self.assertTrue(app.info)
        app.button(key='results_new').click().run()
        self.assertEqual(app.session_state['page'], 'Neue Recherche')

    def test_stopped_and_manual(self):
        self.job('Bern', 'Läuft')
        core.new_job({'manual': True})
        self.replace(core, 'state', side_effect=AssertionError('Full snapshot'))
        app = self.app.run()
        self.assertFalse(app.exception)
        self.assertIn('Unterbrochen', [x.value for x in app.text])
        self.assertIn('Manuelle Liste', app.selectbox[0].options)

    def test_direct_download_view(self):
        path = self.job('Bern', 'Pausiert')
        self.app.session_state['research_detail'] = str(path)
        app = self.app.run()
        self.assertFalse(app.exception)
        self.assertTrue(app.button(key='resume'+path.name))
        self.assertEqual(core.state(path)['status'], 'Pausiert')

    def test_damaged_metadata(self):
        path = self.job('Bern', 'Pausiert')
        self.job('Basel', 'Abgeschlossen')
        with core.store().transaction(write=True) as conn:
            conn.execute("UPDATE researches SET parameters='invalid' WHERE id=?", (path.name,))
        app = self.app.run()
        self.assertTrue(app.error)
        self.assertEqual(len(app.metric), 1)

    def test_active_job(self):
        from fundspace.ui import ui_results
        path = self.job('Bern', 'Läuft')
        self.replace(ui_results, 'running', return_value=True)
        self.replace(ui_results, 'worker_state', return_value={'job': path})
        app = self.app.run()
        self.assertFalse(app.exception)
        self.assertIn('Läuft', [x.value for x in app.text])

    def test_main_navigation(self):
        path = core.new_job({'manual': True})
        core.manual(path, 'Test', 'Verein', 'Ort', 'Kultur', 'Quelle')
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / 'src/fundspace/app.py',
                                default_timeout=30)
        app.session_state['page'] = 'Meine Recherchen'
        app.run()
        self.assertFalse(app.exception)
        app.button(key='open_research_'+path.name).click().run()
        self.assertEqual(len(app.get('download_button')), 1)
        app.button(key='fs_nav_KI-Bewertungen').click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any('Vereinsprofile' in message.value for message in app.info))
