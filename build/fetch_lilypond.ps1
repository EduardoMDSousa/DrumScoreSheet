# Downloads the official portable LilyPond for Windows and extracts it into the
# repository as "lilypond-<version>", which is where build\build_windows.ps1
# looks for it. The portable LilyPond distribution already contains its own
# Python interpreter, so nothing else has to be installed.

param(
    [string]$Version = "2.26.0"
)

$ErrorActionPreference = "Stop"
$workspace_root = Split-Path -Parent "$PSScriptRoot"
$target = Join-Path $workspace_root "lilypond-$Version"

if (Test-Path (Join-Path $target "bin\lilypond.exe")) {
    Write-Output "LilyPond $Version is already available at $target"
    exit 0
}

$url = "https://gitlab.com/lilypond/lilypond/-/releases/v$Version/downloads/lilypond-$Version-mingw-x86_64.zip"
$zip = Join-Path $env:TEMP "lilypond-$Version-mingw-x86_64.zip"

Write-Output "Downloading $url"
Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing

Write-Output "Extracting $zip into $workspace_root"
Expand-Archive -LiteralPath $zip -DestinationPath $workspace_root -Force

if (!(Test-Path (Join-Path $target "bin\lilypond.exe"))) {
    throw "LilyPond was not extracted as expected: $target\bin\lilypond.exe was not found."
}

Write-Output "LilyPond $Version ready at $target"