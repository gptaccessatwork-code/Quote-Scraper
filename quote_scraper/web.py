"""NiceGUI page with independent state and background I/O for each browser client."""

import logging
from logging.handlers import RotatingFileHandler
from threading import Event

from nicegui import app, run, ui

from .config import PROJECT_ROOT, Settings, load_settings
from .service import SearchError, SearchOutcome, search_quotes
from .styles import APP_CSS

LOGGER = logging.getLogger(__name__)


class QuotePage:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.busy = False
        self.cancel = Event()
        self.client = ui.context.client
        self.client.on_disconnect(self.cancel.set)

    def build(self):
        ui.add_css(APP_CSS)
        ui.colors(primary='#6fc926', secondary='#65d5a7', accent='#55b993', dark='#081116')
        ui.dark_mode().enable()
        with ui.column().classes('app-shell w-full no-wrap gap-0'):
            with ui.row().classes('topbar w-full items-center no-wrap'):
                with ui.element('div').classes('logo-mark flex items-center justify-center'):
                    ui.icon('manage_search', size='24px')
                with ui.column().classes('gap-0'):
                    ui.label('Excel Scraper for Quotes').classes('brand-title')
                    ui.label('AMAT Suite of Apps').classes('brand-sub')
                ui.space()
                ui.label('OneDrive source').classes('status-pill desktop-only')
            with ui.column().classes('page-wrap gap-6 grow'):
                with ui.column().classes('gap-2'):
                    ui.label('Quote lookup').classes('eyebrow')
                    ui.label('Find your system quote').classes('page-title')
                    ui.label('Look up system type, quoted hours and notes from the quote workbooks.').classes('subtitle')
                with ui.card().classes('panel gap-4'):
                    ui.label('System number').classes('field-label')
                    with ui.element('div').classes('search-row'):
                        self.number = ui.input(placeholder='e.g. B10183-PJ-ZGPC').props('outlined').classes('amat-input search-input')
                        self.number.on('keydown.enter', self.search)
                        self.search_button = ui.button('Search quotes', icon='search', on_click=self.search).props('unelevated no-caps').classes('primary-btn')
                        self.clear_button = ui.button('Clear', on_click=self.clear).props('no-caps flat').classes('secondary-btn')
                    ui.label('Enter the full system number. Searches ignore letter case and surrounding spaces.').classes('muted')
                self.results = ui.column().classes('w-full')
                self.show_message('Enter a system number', 'Search the quote workbooks to see the matching quote.', 'description')
            with ui.row().classes('statusbar w-full items-center'):
                self.status = ui.label('Ready')
                ui.space()
                ui.label('Quote Finder · v2.0')

    def show_message(self, title: str, detail: str, icon: str):
        self.results.clear()
        with self.results:
            with ui.card().classes('panel empty-state gap-3'):
                ui.icon(icon, size='36px').classes('muted')
                ui.label(title).classes('text-xl')
                ui.label(detail).classes('muted')

    def show_outcome(self, outcome: SearchOutcome, number: str):
        self.results.clear()
        with self.results:
            if outcome.result:
                with ui.card().classes('panel gap-6'):
                    with ui.row().classes('w-full items-center'):
                        ui.label('Quote details').classes('text-xl')
                        ui.space()
                        ui.label(number.upper()).classes('status-pill')
                    with ui.element('div').classes('result-grid'):
                        for label, key in [('System type', 'system_type'), ('Hours', 'hours'), ('Found in', 'filename')]:
                            with ui.column().classes('gap-1 min-w-0'):
                                ui.label(label).classes('field-label')
                                ui.label(outcome.result[key]).classes('result-value')
                    ui.separator()
                    ui.label('Notes').classes('field-label')
                    ui.label(outcome.result['notes']).classes('notes w-full')
            else:
                title = 'Search incomplete' if outcome.skipped_files else 'No matching quote'
                detail = ('No match was found in the workbooks that could be read.' if outcome.skipped_files
                          else f'No quote was found for {number}. Check the number or sync the latest quote workbook.')
                self.show_message(title, detail, 'search_off')
            if outcome.skipped_files:
                with self.results:
                    with ui.card().classes('panel gap-2'):
                        ui.label(f'{len(outcome.skipped_files)} workbook(s) could not be read. Results may be incomplete.').classes('warning')
                        ui.label('Ask the host operator to ensure these files are available offline and readable:').classes('muted')
                        for filename in outcome.skipped_files:
                            ui.label(filename).classes('warning')
        self.status.set_text(f'{outcome.files_searched} workbook(s) searched · {len(outcome.skipped_files)} skipped')

    async def search(self):
        if self.busy:
            return
        number = (self.number.value or '').strip()
        if not number:
            ui.notify('Please enter a system number.', type='warning')
            return
        self.busy = True
        self.cancel.clear()
        for control in (self.number, self.search_button, self.clear_button):
            control.disable()
        self.show_message('Searching quote workbooks…', 'Please wait while the quote files are searched.', 'manage_search')
        with self.results:
            ui.spinner(size='28px').classes('self-center')
        self.status.set_text('Searching…')
        try:
            outcome = await run.io_bound(search_quotes, self.settings.excel_folder, number, self.cancel)
            if not self.cancel.is_set():
                self.show_outcome(outcome, number)
        except SearchError as error:
            if not self.cancel.is_set():
                self.show_message('Search unavailable', str(error), 'warning_amber')
                self.status.set_text('Search unavailable')
        except Exception:
            LOGGER.exception('Unexpected quote search failure')
            if not self.cancel.is_set():
                self.show_message('Search failed', 'An unexpected error occurred. Ask the host operator to check the application log.', 'error_outline')
                self.status.set_text('Search failed')
        finally:
            self.busy = False
            if not self.cancel.is_set():
                for control in (self.number, self.search_button, self.clear_button):
                    control.enable()

    def clear(self):
        if self.busy:
            return
        self.number.set_value('')
        self.status.set_text('Ready')
        self.show_message('Enter a system number', 'Search the quote workbooks to see the matching quote.', 'description')
        self.number.run_method('focus')


def register_pages(settings: Settings):
    @ui.page('/')
    def index():
        QuotePage(settings).build()

    @app.get('/health')
    def health():
        return {'status': 'ok', 'source_available': settings.excel_folder.is_dir()}


def main():
    settings = load_settings()
    log_directory = PROJECT_ROOT / 'logs'
    log_directory.mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s',
                        handlers=[logging.StreamHandler(), RotatingFileHandler(log_directory / 'quote_scraper.log', maxBytes=2_000_000, backupCount=5, encoding='utf-8')])
    LOGGER.info('Starting quote scraper on port %d', settings.port)
    register_pages(settings)
    ui.run(host=settings.host, port=settings.port, title='Excel Scraper for Quotes',
           dark=True, show=False, reload=False, favicon='🔎')
