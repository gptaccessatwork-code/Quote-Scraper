from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import patch
from types import SimpleNamespace

from openpyxl import Workbook

from quote_scraper.config import load_settings
from quote_scraper.service import SearchError, search_quotes


class QuoteSearchTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def workbook(self, filename, number=' SYS-123 ', hours=0, notes='Line one\nLine two'):
        workbook = Workbook()
        workbook.active.append(['ignored', None, None, 'SYS-123', None, None, None, 'Wrong sheet'])
        sheet = workbook.create_sheet('Active quotes')
        workbook.active = 1
        sheet.append([None, None, None, number, None, None, None, 'Type A', None, hours, None, None, None, notes])
        workbook.save(self.folder / filename)
        workbook.close()

    def test_active_sheet_exact_match_and_zero_hours(self):
        self.workbook('quote.xlsx')
        outcome = search_quotes(self.folder, '  sys-123  ')
        self.assertEqual(outcome.result, {'system_type': 'Type A', 'hours': '0', 'notes': 'Line one\nLine two', 'filename': 'quote.xlsx'})
        self.assertIsNone(search_quotes(self.folder, 'SYS').result)

    def test_first_match_order_ignores_temporary_workbooks(self):
        self.workbook('z.xlsx', hours=99)
        self.workbook('a.XLSX', hours=12)
        (self.folder / '~$lock.xlsx').write_bytes(b'not a workbook')
        result = search_quotes(self.folder, 'SYS-123')
        self.assertEqual(result.result['hours'], '12')
        self.assertEqual(result.skipped_files, ())

    def test_corrupt_workbook_reports_incomplete_or_partial_match(self):
        (self.folder / 'a.xlsx').write_bytes(b'not a workbook')
        self.workbook('b.xlsx', number='OTHER')
        outcome = search_quotes(self.folder, 'SYS-123')
        self.assertIsNone(outcome.result)
        self.assertEqual(outcome.files_searched, 1)
        self.assertEqual(outcome.skipped_files, ('a.xlsx',))
        self.workbook('b.xlsx')
        self.assertIsNotNone(search_quotes(self.folder, 'SYS-123').result)
        # Readers release handles so the file can be replaced immediately.
        (self.folder / 'b.xlsx').unlink()

    def test_fresh_search_reads_new_values(self):
        self.workbook('quote.xlsx', hours=10)
        self.assertEqual(search_quotes(self.folder, 'SYS-123').result['hours'], '10')
        self.workbook('quote.xlsx', hours=20, notes=None)
        result = search_quotes(self.folder, 'SYS-123').result
        self.assertEqual(result['hours'], '20')
        self.assertEqual(result['notes'], '—')

    def test_invalid_input_empty_and_missing_folder(self):
        for folder, number in [(self.folder, ''), (self.folder, 'SYS'), (self.folder / 'missing', 'SYS')]:
            with self.assertRaises(SearchError):
                search_quotes(folder, number)

    def test_cancelled_search(self):
        self.workbook('quote.xlsx')
        cancel = Event()
        cancel.set()
        with self.assertRaisesRegex(SearchError, 'cancelled'):
            search_quotes(self.folder, 'SYS', cancel)

    def test_locked_file_is_reported(self):
        self.workbook('quote.xlsx')
        with patch('quote_scraper.service.load_workbook', side_effect=PermissionError('locked')):
            outcome = search_quotes(self.folder, 'SYS-123')
        self.assertEqual(outcome.skipped_files, ('quote.xlsx',))
        self.assertEqual(outcome.files_searched, 0)

    def test_config_paths_are_relative_to_config_and_persist(self):
        config = self.folder / 'scraper.json'
        config.write_text('{"port": 8120, "excel_folder": "quotes"}', encoding='utf-8')
        first = load_settings(config)
        self.assertEqual(first.excel_folder, self.folder / 'quotes')
        self.assertEqual(first.port, 8120)
        self.assertEqual(first, load_settings(config))
        config.write_text('{"port": true}', encoding='utf-8')
        with self.assertRaises(ValueError):
            load_settings(config)

    def test_legacy_xls_reader_and_resource_release(self):
        (self.folder / 'legacy.xls').write_bytes(b'fixture')
        sheet = SimpleNamespace(sheet_selected=True, nrows=1,
                                row_values=lambda _: [None, None, None, 'SYS-123', None, None, None, 'Legacy', None, 0])
        released = []
        workbook = SimpleNamespace(sheets=lambda: [sheet], release_resources=lambda: released.append(True))
        with patch('quote_scraper.service.open_workbook', return_value=workbook):
            outcome = search_quotes(self.folder, 'SYS-123')
        self.assertEqual(outcome.result['system_type'], 'Legacy')
        self.assertEqual(outcome.result['hours'], '0')
        self.assertEqual(released, [True])


if __name__ == '__main__':
    unittest.main()
