[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$projectDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
$virtualDirectory = Join-Path $projectDirectory '.venv'
$virtualPython = Join-Path $virtualDirectory 'Scripts\python.exe'

if (-not (Test-Path -LiteralPath $virtualPython)) {
    & py -3 -m venv $virtualDirectory
    if ($LASTEXITCODE -ne 0) { throw 'Python environment creation failed. Install Python 3.11-3.13 and rerun setup.' }
}
& $virtualPython -c "import importlib.util, sys; sys.exit(0 if importlib.util.find_spec('pip') else 1)"
if ($LASTEXITCODE -ne 0) {
    & $virtualPython -m ensurepip --upgrade
    if ($LASTEXITCODE -ne 0) { throw 'pip setup failed. Rerun setup after checking Python and directory permissions.' }
}
& $virtualPython -m pip install -r (Join-Path $projectDirectory 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
Write-Host 'Setup complete. Start with .\Start-LAN-Server.ps1'
