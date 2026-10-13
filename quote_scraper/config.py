"""Persistent host configuration, independent of the launch directory."""

from dataclasses import dataclass
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    excel_folder: Path


def load_settings(path: Path = PROJECT_ROOT / 'scraper.json') -> Settings:
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise ValueError('Cannot read scraper.json. Check that it exists and contains valid JSON.') from error
    if not isinstance(data, dict):
        raise ValueError('scraper.json must contain a JSON object.')
    host = data.get('host', '0.0.0.0')
    port = data.get('port', 8101)
    folder = data.get('excel_folder', 'excel_files')
    if not isinstance(host, str) or not host.strip():
        raise ValueError('host must be a non-empty string.')
    if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
        raise ValueError('port must be an integer between 1 and 65535.')
    if not isinstance(folder, str) or not folder.strip():
        raise ValueError('excel_folder must be a non-empty path.')
    source = Path(folder).expanduser()
    if not source.is_absolute():
        source = path.resolve().parent / source
    return Settings(host.strip(), port, source.resolve())
