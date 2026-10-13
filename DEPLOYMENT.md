# Host Quote Finder on another Windows PC

Package version: 2.0.0

1. Copy `Excel-Quote-Scraper-NiceGUI-2.0.0.zip` to the host PC and extract the
   entire folder to a stable location, for example `C:\ASA\QuoteFinder`.
2. Install Python 3.11, 3.12 or 3.13 with the Python Launcher (`py.exe`).
3. Sync the **AMAT / System Quote Requests / excel_files** OneDrive folder to
   that PC. Select **Always keep on this device** so the workbooks are readable.
4. Edit `scraper.json` in the extracted folder. Set `excel_folder` to that PC's
   actual OneDrive path. The supplied value is the original host's path; the
   Windows username and OneDrive location may differ on the new host. Use
   forward slashes in JSON to avoid needing to escape backslashes, for example:

   ```json
   {
     "host": "0.0.0.0",
     "port": 8101,
     "excel_folder": "C:/Users/NEW_USERNAME/OneDrive - Ichor Systems/AMAT/System Quote Requests/excel_files"
   }
   ```

5. Double-click `setup.bat` once to create the local Python environment and install
   dependencies. Internet or an approved internal Python package index is required.
6. Double-click `start_server.bat` to start hosting. Keep its window open while the
   app is in use. Open `http://localhost:8101/` on the host and
   `http://NEW_HOSTNAME:8101/` on other PCs. Ctrl+C stops the server.
7. Allow inbound TCP port `8101` under your company's firewall policy. Clients
   must have network access to the host. If the port is already occupied, change
   it in `scraper.json` and update the URLs and firewall rule to match.
8. On the ASA host, edit the existing `quote_scraper` entry in `launcher.json`
   to use `http://NEW_HOSTNAME:8101/` and restart ASA. If the entry is missing,
   add this object to the existing `applications` array, preserving other apps:

   ```json
   {
     "id": "quote_scraper",
     "name": "Excel Scraper for Quotes",
     "description": "Find system types, quoted hours and notes in synced OneDrive quote workbooks.",
     "url": "http://NEW_HOSTNAME:8101/",
     "status": "available",
     "icon": "manage_search"
   }
   ```

ASA links to this independent server; both servers must be running. Searches read
the configured folder on the quote host. Browsers do not read files on client PCs.
Changes to `scraper.json` take effect after restarting the quote server.

## Check the deployment

From PowerShell in the extracted folder:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Invoke-RestMethod http://localhost:8101/health
```

Health should report `status: ok` and `source_available: true`. Then look up a known
system number in the browser to confirm the OneDrive files can be read. Review
`logs/quote_scraper.log` for unexpected failures.

The ZIP contains the NiceGUI source, configuration, tests, setup/start scripts and
file checksums. Source workbooks, the original desktop executable, credentials,
logs and virtual environments are excluded. Setup creates a fresh environment
on the destination PC; this is a Python server package, not a standalone executable.

## Optional automatic startup

Use Windows Task Scheduler with the Windows account that has access to the synced
OneDrive folder. Configure an **At log on** trigger for that account:

- Program: `powershell.exe`
- Arguments: `-NoProfile -ExecutionPolicy Bypass -File "C:\ASA\QuoteFinder\Start-LAN-Server.ps1"`
- Start in: `C:\ASA\QuoteFinder`

Adjust the paths to the extracted folder and prevent overlapping task instances.

## Build another release

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Build-Release.ps1 -Version 2.0.1
```

The build writes a versioned folder and ZIP under `dist`. It refuses to overwrite
an existing release. `SHA256SUMS.txt` records the original packaged file hashes;
editing configuration after extraction will naturally change that file's hash.
