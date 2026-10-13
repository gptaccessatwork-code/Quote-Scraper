"""Read-only workbook search shared by the desktop and browser interfaces."""

from dataclasses import dataclass
import logging
from pathlib import Path
from threading import Event
from typing import Iterator
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from lxml.etree import XMLSyntaxError
from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException
from xlrd import XLRDError, open_workbook

LOGGER = logging.getLogger(__name__)


class SearchError(ValueError):
    """An actionable search failure."""


@dataclass(frozen=True)
class SearchOutcome:
    result: dict[str, str] | None
    files_searched: int
    skipped_files: tuple[str, ...]


def display_value(value: object) -> str:
    return str(value).strip() if value is not None and str(value).strip() else '—'


def workbook_rows(path: Path) -> Iterator[tuple]:
    if path.suffix.lower() == '.xls':
        workbook = open_workbook(str(path), on_demand=True)
        try:
            # xlrd exposes the selected sheet flag for legacy workbooks.
            sheets = workbook.sheets()
            sheet = next((item for item in sheets if item.sheet_selected), sheets[0])
            for index in range(sheet.nrows):
                yield tuple(sheet.row_values(index))
        finally:
            workbook.release_resources()
    else:
        # A file handle also permits uppercase extensions and always closes on failure.
        with path.open('rb') as source:
            workbook = load_workbook(source, read_only=True, data_only=True)
            try:
                sheet = workbook.active
                if sheet is None:
                    raise SearchError('Workbook has no active worksheet.')
                yield from sheet.iter_rows(max_col=14, values_only=True)
            finally:
                workbook.close()


def search_quotes(folder: Path, system_number: str, cancel: Event | None = None) -> SearchOutcome:
    number = system_number.strip().casefold()
    if not number:
        raise SearchError('Please enter a system number.')
    if not folder.is_dir():
        raise SearchError('The Excel source folder is unavailable. Ask the host operator to check scraper.json and OneDrive sync.')
    try:
        files = sorted(
            (path for path in folder.iterdir() if path.is_file()
             and path.suffix.lower() in {'.xlsx', '.xls'} and not path.name.startswith('~$')),
            key=lambda path: (path.suffix.lower() != '.xlsx', path.name.casefold()),
        )
    except OSError as error:
        raise SearchError('Cannot list the Excel source folder. Check host permissions and OneDrive availability.') from error
    if not files:
        raise SearchError('No Excel files are available in the source folder. Sync the quote workbooks to this PC.')
    skipped: list[str] = []
    searched = 0
    LOGGER.info('Quote search started: %d candidate workbooks', len(files))
    for path in files:
        if cancel is not None and cancel.is_set():
            raise SearchError('Search cancelled.')
        rows = workbook_rows(path)
        try:
            for row in rows:
                if cancel is not None and cancel.is_set():
                    raise SearchError('Search cancelled.')
                if len(row) <= 3 or row[3] is None or str(row[3]).strip().casefold() != number:
                    continue
                result = {
                    'system_type': display_value(row[7] if len(row) > 7 else None),
                    'hours': display_value(row[9] if len(row) > 9 else None),
                    'notes': display_value(row[13] if len(row) > 13 else None),
                    'filename': path.name,
                }
                LOGGER.info('Quote search complete: match found, %d skipped workbooks', len(skipped))
                return SearchOutcome(result, searched + 1, tuple(skipped))
            searched += 1
        except SearchError:
            raise
        except (OSError, ValueError, BadZipFile, InvalidFileException, XLRDError, KeyError, IndexError, ParseError, XMLSyntaxError):
            skipped.append(path.name)
            LOGGER.warning('Skipped unreadable workbook %d (%s)', len(skipped), path.suffix.lower())
        finally:
            rows.close()
    LOGGER.info('Quote search complete: %d read, %d skipped, no match', searched, len(skipped))
    return SearchOutcome(None, searched, tuple(skipped))
