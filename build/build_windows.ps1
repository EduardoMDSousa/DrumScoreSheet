# This file builds DrumScoreSheet for Windows.
#
# It has three stages:
# 1. Use pyinstaller to create a "one directory" version of the application,
#    including a .exe file. Python is bundled inside the PyInstaller output, so
#    the installed application does not need a separate Python installation.
# 2. Copy a portable LilyPond distribution next to the executable as
#    "lilypond". LilyPond for Windows ships its own Python interpreter, so the
#    resulting folder can engrave scores without installing LilyPond.
# 3. Use NSIS to create a single installer for this packaged version.
#
# It expects that the environment has been previously set up by the
# install_windows.ps1 script. LilyPond can be provided with the LILYPOND_DIR
# environment variable, a "lilypond" or "lilypond-*" folder inside the
# repository, or a "lilypond-*" folder next to the repository. Use
# build/fetch_lilypond.ps1 to download the official portable LilyPond.

Set-Item Env:PYTHONIOENCODING UTF-8

$app_name = "DrumScoreSheet"
$workspace_root = Split-Path -Parent "$PSScriptRoot"
Write-Output "$workspace_root"
if (!(Test-Path "$workspace_root\build\dist" -PathType Container)) {
    New-Item -ItemType Directory -Force -Path "$workspace_root\build\dist"
}
if (!(Test-Path "$workspace_root\build\output" -PathType Container)) {
    New-Item -ItemType Directory -Force -Path "$workspace_root\build\output"
}

function Get-PythonExe {
    $venv_python = "$workspace_root\.venv\Scripts\python.exe"
    if (Test-Path $venv_python) {
        return $venv_python
    }
    return "python"
}

function Get-LRelease {
    $command = Get-Command lrelease -ErrorAction SilentlyContinue
    if ($command) {
        return $command.Source
    }

    $pyqt_lrelease = & $python -c "import pathlib, PyQt5; print(pathlib.Path(PyQt5.__file__).parent / 'Qt5' / 'bin' / 'lrelease.exe')" 2>$null
    if ($LASTEXITCODE -eq 0 -and (Test-Path "$pyqt_lrelease")) {
        return "$pyqt_lrelease"
    }

    $qt_tools_lrelease = & $python -c "import importlib.util, pathlib; spec = importlib.util.find_spec('qt5_applications'); print(pathlib.Path(next(iter(spec.submodule_search_locations))) / 'Qt' / 'bin' / 'lrelease.exe' if spec and spec.submodule_search_locations else '')" 2>$null
    if ($LASTEXITCODE -eq 0 -and (Test-Path "$qt_tools_lrelease")) {
        return "$qt_tools_lrelease"
    }

    $searchRoots = @()
    if ($env:QTDIR) {
        $searchRoots += $env:QTDIR
    }
    $searchRoots += "C:\Qt"
    if ($env:USERPROFILE) {
        $searchRoots += (Join-Path $env:USERPROFILE "Qt")
    }

    foreach ($root in ($searchRoots | Select-Object -Unique)) {
        if (!(Test-Path $root)) {
            continue
        }
        $matches = Get-ChildItem -Path $root -Recurse -Filter lrelease.exe `
                                 -ErrorAction SilentlyContinue | `
            Sort-Object FullName -Descending
        if ($matches) {
            return $matches[0].FullName
        }
    }

    throw "Could not find lrelease. Install Qt translation tools, add lrelease to PATH, or install a Qt desktop kit under C:\Qt."
}

function Get-MakeNSIS {
    if ($env:MAKENSIS -and (Test-Path $env:MAKENSIS)) {
        return $env:MAKENSIS
    }
    $command = Get-Command makensis -ErrorAction SilentlyContinue
    if ($command) {
        return $command.Source
    }
    foreach ($candidate in @(
        "C:\Program Files (x86)\NSIS\makensis.exe",
        "C:\Program Files\NSIS\makensis.exe",
        "$env:ProgramData\chocolatey\bin\makensis.exe",
        "$env:LOCALAPPDATA\Programs\NSIS\makensis.exe")) {
        if ($candidate -and (Test-Path $candidate)) {
            return $candidate
        }
    }
    # Portable NSIS folders: build\tools\* and %LOCALAPPDATA%\nsis*
    $searchRoots = @((Join-Path $workspace_root "build\tools"))
    if ($env:LOCALAPPDATA) {
        $searchRoots += (Get-ChildItem -Path $env:LOCALAPPDATA -Directory -Filter "nsis*" `
                                        -ErrorAction SilentlyContinue | `
            ForEach-Object { $_.FullName })
    }
    foreach ($root in $searchRoots) {
        if (!$root -or !(Test-Path $root)) {
            continue
        }
        $found = Get-ChildItem -Path $root -Recurse -Filter "makensis.exe" `
                               -ErrorAction SilentlyContinue | `
            Sort-Object { $_.FullName.Length } | Select-Object -First 1
        if ($found) {
            return $found.FullName
        }
    }
    throw ("Could not find makensis. Install NSIS (https://nsis.sourceforge.io/), " +
           "extract the portable NSIS zip into build\tools\nsis or " +
           "%LOCALAPPDATA%\nsis-3.13 and run this script again, or set the " +
           "MAKENSIS environment variable to the full path of makensis.exe.")
}

function Get-LilyPondDir {
    $candidates = @()
    if ($env:LILYPOND_DIR) {
        $candidates += $env:LILYPOND_DIR
    }
    $candidates += (Join-Path $workspace_root "lilypond")
    $searchRoots = @($workspace_root)
    $parent = Split-Path -Parent $workspace_root
    if ($parent) {
        $searchRoots += $parent
    }
    foreach ($root in $searchRoots) {
        if (!(Test-Path $root)) {
            continue
        }
        $candidates += (Get-ChildItem -Path $root -Directory -Filter "lilypond-*" `
                                      -ErrorAction SilentlyContinue | `
            Sort-Object Name -Descending | ForEach-Object { $_.FullName })
    }
    foreach ($candidate in $candidates) {
        if (!$candidate -or !(Test-Path $candidate)) {
            continue
        }
        foreach ($exe in @("bin\lilypond.exe", "usr\bin\lilypond.exe")) {
            if (Test-Path (Join-Path $candidate $exe)) {
                return (Resolve-Path $candidate).Path
            }
        }
    }
    throw ("LilyPond was not found. Run build\fetch_lilypond.ps1 to download " +
           "the portable LilyPond for Windows, place the extracted folder next " +
           "to this repository as lilypond-2.26.0, or set LILYPOND_DIR.")
}

$python = Get-PythonExe
$lrelease = Get-LRelease
$makensis = Get-MakeNSIS
$lilypond_dir = Get-LilyPondDir
$version = (Get-Content "$workspace_root\VERSION" -Raw).Trim()
Write-Output "LilyPond source: $lilypond_dir"
Write-Output "Application version: $version"

# Compile translation files
Write-Output "Compiling translations..."
& $lrelease "$workspace_root\src\i18n\drumscoresheet_en.ts" -qm "$workspace_root\src\i18n\drumscoresheet_en.qm"
& $lrelease "$workspace_root\src\i18n\drumscoresheet_es.ts" -qm "$workspace_root\src\i18n\drumscoresheet_es.qm"
& $lrelease "$workspace_root\src\i18n\drumscoresheet_de.ts" -qm "$workspace_root\src\i18n\drumscoresheet_de.qm"
& $lrelease "$workspace_root\src\i18n\drumscoresheet_zh_TW.ts" -qm "$workspace_root\src\i18n\drumscoresheet_zh_TW.qm"
& $lrelease "$workspace_root\src\i18n\drumscoresheet_pt_PT.ts" -qm "$workspace_root\src\i18n\drumscoresheet_pt_PT.qm"

# Activation code protection: bake the secret (never committed) into the build.
# Create build\activation_secret.txt (gitignored) with a random secret to enable
# the activation dialog; without it the installer is built unprotected.
$activation_secret_file = Join-Path $workspace_root "build\activation_secret.txt"
$activation_module = Join-Path $workspace_root "src\DBActivationSecret.py"
if (Test-Path $activation_secret_file) {
    $activation_secret = (Get-Content $activation_secret_file -Raw).Trim()
    if ($activation_secret) {
        "ACTIVATION_SECRET = '$activation_secret'" | Set-Content -Path $activation_module -Encoding ASCII
        Write-Output "Activation protection: enabled"
    }
} else {
    Remove-Item $activation_module -ErrorAction SilentlyContinue
    Write-Output "Activation protection: disabled (build\activation_secret.txt not found)"
}

& $python -m PyInstaller -w -D -y `
  --name $app_name `
  --hidden-import=PyQt5.QtCore `
  --hidden-import=PyQt5.QtGui `
  --hidden-import=PyQt5.QtWidgets `
  --hidden-import=PyQt5.QtPrintSupport `
  "--add-data=$workspace_root\src\i18n\drumscoresheet_en.qm;i18n" `
  "--add-data=$workspace_root\src\i18n\drumscoresheet_es.qm;i18n" `
  "--add-data=$workspace_root\src\i18n\drumscoresheet_de.qm;i18n" `
  "--add-data=$workspace_root\src\i18n\drumscoresheet_zh_TW.qm;i18n" `
  "--add-data=$workspace_root\src\i18n\drumscoresheet_pt_PT.qm;i18n" `
  "--add-data=$workspace_root\src\GUI\fonts;GUI\fonts" `
  --distpath "$workspace_root\build\dist" `
  --specpath "$workspace_root\build\tmp" `
  --workpath "$workspace_root\build\tmp" `
  -i "$workspace_root\src\GUI\Icons\drumscoresheet.ico" `
  "$workspace_root\src\DrumScoreSheet.py"
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE."
}

$dist_app = "$workspace_root\build\dist\$app_name"
if (!(Test-Path "$dist_app\$app_name.exe")) {
    throw "PyInstaller did not create $dist_app\$app_name.exe."
}

# Bundle the portable LilyPond distribution (it contains its own Python).
Write-Output "Bundling LilyPond into $dist_app\lilypond..."
$bundled_lilypond = "$dist_app\lilypond"
if (Test-Path $bundled_lilypond) {
    Remove-Item -Recurse -Force $bundled_lilypond
}
robocopy $lilypond_dir $bundled_lilypond /E /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) {
    throw "Could not copy LilyPond from $lilypond_dir (robocopy exit code $LASTEXITCODE)."
}
if (!(Test-Path "$bundled_lilypond\bin\lilypond.exe") -and `
        !(Test-Path "$bundled_lilypond\usr\bin\lilypond.exe")) {
    throw "The bundled LilyPond folder does not contain lilypond.exe: $bundled_lilypond"
}

Copy-Item "$workspace_root\COPYING.txt" "$workspace_root\build\dist"
Copy-Item "$workspace_root\build\$app_name.nsi" "$workspace_root\build\dist\"
$icon_file = "$workspace_root\src\GUI\Icons\drumscoresheet.ico"
if (Test-Path $icon_file) {
    Copy-Item $icon_file "$workspace_root\build\dist\drumscoresheet.ico"
}
Set-Location "$workspace_root\build\dist"
if (Test-Path "$workspace_root\build\dist\drumscoresheet.ico") {
    & $makensis "/DVERSION=$version.0" "/DICON_FILE=drumscoresheet.ico" "$workspace_root\build\dist\$app_name.nsi"
} else {
    & $makensis "/DVERSION=$version.0" "$workspace_root\build\dist\$app_name.nsi"
}
if ($LASTEXITCODE -ne 0) {
    throw "NSIS failed with exit code $LASTEXITCODE."
}
Move-Item "$app_name*setup.exe" "$workspace_root\build\output" -Force
Set-Location "$workspace_root"
Write-Output "Installer written to $workspace_root\build\output"
