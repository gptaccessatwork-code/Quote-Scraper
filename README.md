# Excel Scraper for Quotes — NiceGUI

The browser app runs on the Windows PC containing the synced OneDrive quote files.
Every search reads the configured OneDrive folder on that PC:
`C:\Users\kmageshkumar\OneDrive - Ichor Systems\AMAT\System Quote Requests\excel_files`.
Client PCs need only a browser.

The interface uses the dark green theme, lime buttons, typography and cards from
Delta BOM Generator and AMAT System Type Identifier. Searches run in background
workers; each browser client has separate input, status and results.

## Run on the OneDrive host

For a transferable ZIP and second-PC instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).
Build the package with `powershell -NoProfile -ExecutionPolicy Bypass -File .\Build-Release.ps1`.
The release is written to `dist\Excel-Quote-Scraper-NiceGUI-2.0.0.zip`.

Install Python 3.11–3.13 with the Python Launcher, then run in PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Setup-LAN-Host.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-LAN-Server.ps1
```

Setup installs dependencies into this project's `.venv`. Start does not reinstall
packages. Keep the server running while colleagues use it; Ctrl+C stops it.
Open `http://localhost:8101/` on the host or `http://SG1WPF5LM0PD:8101/` on the LAN.
If deployed to another PC, substitute its hostname in the URL and ASA registry.
The host's network/firewall policy must allow inbound TCP 8101 from client PCs.

## Source and settings

Edit `scraper.json` and restart to persistently configure the bind address, port
and source folder. Relative folder paths resolve beside the configuration file,
regardless of the working directory. An absolute OneDrive folder is also supported.
The checked-in configuration points to the quote folder shown above.
Keep the source folder synced and select OneDrive **Always keep on this device**
for reliable reading. New and updated files are read on the next search; there is
no stale workbook cache and the source files are never modified.

The first matching row on the active worksheet is returned, using an exact,
case-insensitive match after trimming spaces in column D. System type comes from
H, hours from J and notes from N. Zero hours remain `0`; missing values display
an em dash. Cached formula values are read without recalculating Excel formulas.
Supported formats are `.xlsx` and legacy `.xls`; temporary `~$` files are excluded.
Search order is deterministic: `.xlsx` files in filename order, then `.xls` files
in filename order. This preserves the original first-match workflow rather than
assuming that the latest quote is always the desired one.

Unreadable files are listed as warnings. If no match is found and files were
skipped, the result says **Search incomplete**. Missing folders, empty folders and
unexpected failures show actionable messages. Logs rotate in `logs/quote_scraper.log`.
`GET /health` reports server health and whether the configured folder exists.

## ASA integration

The sibling `ASA - AMAT Suite of Apps/launcher.json` includes this app at
`http://SG1WPF5LM0PD:8101/`. Restart ASA to load the new card. ASA opens the quote
app in a separate tab; it does not start or supervise the quote server. If ASA runs
from an extracted release on another PC, copy the updated registry there too.

## Validation and legacy desktop

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`system_scraper.py` remains an optional PySide6 desktop entry point and now shares
the workbook search service. To run it, install PySide6 in addition to the listed
dependencies. The existing packaged `.exe` is unchanged; rebuilding it is a
separate packaging operation. The NiceGUI entry point is `app.py`.
