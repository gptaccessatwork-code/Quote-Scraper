[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$projectDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
$virtualPython = Join-Path $projectDirectory '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $virtualPython)) {
    throw 'Python environment not found. Run .\Setup-LAN-Host.ps1 first.'
}
Push-Location -LiteralPath $projectDirectory
try {
    $configuration = Get-Content -LiteralPath (Join-Path $projectDirectory 'scraper.json') -Raw | ConvertFrom-Json
    Write-Host "Quote Finder is starting. Open http://$($env:COMPUTERNAME):$($configuration.port)/"
    Write-Host 'Press Ctrl+C to stop the server.'
    & $virtualPython (Join-Path $projectDirectory 'app.py')
    if ($LASTEXITCODE -ne 0) { throw 'Quote Finder stopped with an error. Check the console and logs.' }
}
finally {
    Pop-Location
}
