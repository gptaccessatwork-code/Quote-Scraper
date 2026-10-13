"""Exercise NiceGUI page callbacks without requiring a browser installation."""

import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from nicegui import Client
from nicegui.page import page
from openpyxl import Workbook

from quote_scraper.config import Settings
from quote_scraper.web import QuotePage


async def threaded_io(function, *args):
    return await asyncio.to_thread(function, *args)


class QuotePageTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.settings = Settings('127.0.0.1', 8101, self.folder)

    def make_page(self):
        client = Client(page('/test'))
        self.addCleanup(client.delete)
        with client:
            screen = QuotePage(self.settings)
            screen.build()
        return client, screen

    def texts(self, client):
        return [getattr(element, 'text', '') for element in client.elements.values()]

    async def test_search_clear_and_session_isolation(self):
        workbook = Workbook()
        workbook.active.append([None, None, None, 'SYS-123', None, None, None, 'Type A', None, 0])
        workbook.save(self.folder / 'quote.xlsx')
        workbook.close()
        first_client, first = self.make_page()
        second_client, second = self.make_page()
        first.number.set_value('SYS-123')
        with first_client, patch('quote_scraper.web.run.io_bound', side_effect=threaded_io):
            await first.search()
        self.assertIn('Type A', self.texts(first_client))
        self.assertIn('0', self.texts(first_client))
        self.assertNotIn('Type A', self.texts(second_client))
        self.assertEqual(second.number.value, '')
        self.assertFalse(first.busy)
        self.assertTrue(first.search_button.enabled)
        with first_client:
            first.clear()
        self.assertEqual(first.number.value, '')
        self.assertNotIn('Type A', self.texts(first_client))

    async def test_incomplete_search_and_missing_source_reenable_controls(self):
        (self.folder / 'broken.xlsx').write_bytes(b'broken')
        client, screen = self.make_page()
        screen.number.set_value('SYS-123')
        with client, patch('quote_scraper.web.run.io_bound', side_effect=threaded_io):
            await screen.search()
            self.assertIn('Search incomplete', self.texts(client))
            self.assertIn('broken.xlsx', self.texts(client))
            (self.folder / 'broken.xlsx').unlink()
            await screen.search()
        self.assertIn('Search unavailable', self.texts(client))
        self.assertTrue(screen.number.enabled)
        self.assertTrue(screen.clear_button.enabled)


if __name__ == '__main__':
    unittest.main()
