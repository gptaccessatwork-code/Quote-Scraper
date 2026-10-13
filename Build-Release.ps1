[CmdletBinding()]
param(
    [ValidatePattern('^[0-9]+\.[0-9]+\.[0-9]+$')]
    [string]$Version = '2.0.0'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$projectDirectory = (Resolve-Path -LiteralPath $PSScriptRoot).Path
$distDirectory = Join-Path $projectDirectory 'dist'
$packageName = "Excel-Quote-Scraper-NiceGUI-$Version"
$stageDirectory = Join-Path $distDirectory $packageName
$archivePath = Join-Path $distDirectory "$packageName.zip"
if ((Test-Path -LiteralPath $stageDirectory) -or (Test-Path -LiteralPath $archivePath)) {
    throw 'This release already exists. Choose a new version to preserve the previous package.'
}

# Explicit inputs keep local workbooks, environments, logs and credentials out.
$files = @(
    'app.py', 'requirements.txt', 'scraper.json', 'README.md', 'DEPLOYMENT.md',
    'Setup-LAN-Host.ps1', 'Start-LAN-Server.ps1', 'setup.bat', 'start_server.bat',
    'Build-Release.ps1'
)
foreach ($file in $files) {
    if (-not (Test-Path -LiteralPath (Join-Path $projectDirectory $file) -PathType Leaf)) {
        throw "Missing release input: $file"
    }
}
New-Item -ItemType Directory -Path $stageDirectory -Force | Out-Null
foreach ($file in $files) {
    Copy-Item -LiteralPath (Join-Path $projectDirectory $file) -Destination $stageDirectory
}
foreach ($folder in @('quote_scraper', 'tests')) {
    $sourceDirectory = Join-Path $projectDirectory $folder
    $targetDirectory = Join-Path $stageDirectory $folder
    New-Item -ItemType Directory -Path $targetDirectory | Out-Null
    Get-ChildItem -LiteralPath $sourceDirectory -File -Filter '*.py' |
        Copy-Item -Destination $targetDirectory
}
$hashLines = Get-ChildItem -LiteralPath $stageDirectory -Recurse -File | ForEach-Object {
    $relative = $_.FullName.Substring($stageDirectory.Length + 1)
    $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
    "$hash  $relative"
}
Set-Content -LiteralPath (Join-Path $stageDirectory 'SHA256SUMS.txt') -Value $hashLines -Encoding UTF8
Compress-Archive -LiteralPath $stageDirectory -DestinationPath $archivePath -CompressionLevel Optimal
Write-Host "Release created: $archivePath"
