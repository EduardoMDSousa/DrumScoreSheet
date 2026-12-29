# Building DrumScoreSheet

## What the Windows build produces

`build\build_windows.ps1` creates `build\output\DrumScoreSheet-<version>-setup.exe`.
The installer contains:

- the application built with PyInstaller (a `DrumScoreSheet.exe` plus its
  `_internal` folder, including the Python runtime and PyQt5), and
- `lilypond\`, the portable LilyPond distribution (its own Python, GUILE,
  fonts and Ghostscript).

Nothing else has to be installed on the target machine.

## Requirements (Windows)

- Python 3.11 (64-bit) with the modules in `build\requirements-windows.txt`
- Qt translation tools providing `lrelease` (installed by `qt5-tools`; the
  script also finds `lrelease.exe` inside the `qt5_applications` package)
- NSIS (`makensis`). The build script looks for it in `PATH`, in the usual
  install folders, in `%LOCALAPPDATA%\nsis*`, in `build\tools\*`, or at the path
  given by the `MAKENSIS` environment variable. A portable NSIS zip (for
  example `nsis-3.13.zip` extracted to `%LOCALAPPDATA%\nsis-3.13`) is enough
  and does not need administrator rights.
- A portable LilyPond distribution:
  - run `build\fetch_lilypond.ps1` (downloads `lilypond-2.26.0` from
    <https://lilypond.org/> into the repository root), or
  - extract `lilypond-2.26.0-mingw-x86_64.zip` into the repository root, or
  - set `LILYPOND_DIR` to an existing extracted folder.

## Build

```powershell
.\build\fetch_lilypond.ps1
.\build\build_windows.ps1
```

The script compiles the translations, runs PyInstaller
(`--name DrumScoreSheet`), copies the LilyPond folder into
`build\dist\DrumScoreSheet\lilypond`, and compiles
`build\DrumScoreSheet.nsi` with NSIS.

## Testing the result

```powershell
# Application starts far enough to import the main modules
build\dist\DrumScoreSheet\DrumScoreSheet.exe --pyinstaller-test

# Which LilyPond would the build use?
build\dist\DrumScoreSheet\DrumScoreSheet.exe --check-lilypond

# Did every bundled font load?
build\dist\DrumScoreSheet\DrumScoreSheet.exe --check-fonts
```

A silent install into a temporary folder:

```powershell
$installer = "build\output\DrumScoreSheet-1.0.0.0-setup.exe"
Start-Process $installer -ArgumentList "/S", "/D=$env:TEMP\dss_install" -Wait
& "$env:TEMP\dss_install\DrumScoreSheet\DrumScoreSheet.exe" --check-lilypond
# -> $env:TEMP\dss_install\DrumScoreSheet\lilypond\bin\lilypond.exe
```

## Unit tests

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m unittest discover -s src\test
```

## Activation code (optional)

Packaged Windows builds can ask for an **activation code** bound to the
computer. This is a deterrence against casual redistribution of the installer,
not a technical guarantee: the source is GPLv3, so anyone can rebuild it.

- `src/DBActivation.py` derives the code for a computer:
  `HMAC-SHA256(ACTIVATION_SECRET, MachineGuid)[:8]` → `XXXX-XXXX`.
- `build/activation_secret.txt` holds the secret. It is **never committed**
  (`.gitignore`). The build script writes it into the gitignored
  `src/DBActivationSecret.py` before PyInstaller runs:
  - **secret file present** → installer is protected (the app shows
    `QActivationDialog` on first start: the user sends the *computer code* and
    receives an *activation code* back);
  - **secret file missing** → installer is built unprotected (runs from source
    are never protected).
- Generate a user code:

  ```powershell
  .\.venv\Scripts\python.exe build\keygen.py 36C53410-C058-4113-BC55-9F658227D0B9
  # 36C53410-C058-4113-BC55-9F658227D0B9 -> 9520-0D39
  ```

  (`build\keygen.py` with no arguments asks for the computer code; several
  codes can be passed at once.)
- The activation is stored in `QSettings` (`Activation/Code`) for the current
  Windows user; reinstalling on the same computer keeps working with the same
  code.

## Per-user vs all-users installer

`build\DrumScoreSheet.nsi` builds a per-user installer
(`RequestExecutionLevel user`, `HKCU`, `%LOCALAPPDATA%\Programs\DrumScoreSheet`).
To build an all-users installer instead, change `INSTALL_TYPE`, `REG_ROOT`,
`InstallDir` and add `RequestExecutionLevel admin`, as noted in the script.

## Linux and macOS

`build\build_linux.sh` and `build\build_macos.sh` build the application and
name it `DrumScoreSheet`. LilyPond is not bundled there; install it through the
system package manager (`sudo apt install lilypond`) or put a `lilypond`
folder next to the executable.

## Links shown in the application

The manual (**Help → Online Manual**), the About dialog, the support link of
the welcome dialog, the update check and the installer web site all point to
the project repository. The URLs are defined in `src/ProjectInfo.py`
(`DOCS_URL`, `PROJECT_HOME`, `VERSION_CHECK_URL`, ...); the installer web site
is `WEB_SITE` in `build\DrumScoreSheet.nsi`.

`VERSION_CHECK_URL` reads `src/DBVersionNum.py` from the `main` branch of the
repository, so **Help → Check for Updates** reports a new release once that
file is pushed with a higher `DB_VERSION_STRING`. Set it to `None` to disable
the check.

## Version

The version is stored in two places and both must match:

- `VERSION` (`1.0.0`) — used by the build scripts and the GitHub Actions
  workflow, and turned into the installer version (`1.0.0.0`);
- `src/DBVersionNum.py` (`DB_VERSION_STRING = '1.0.0'`) — used by the
  application.

To release a new version, update both files, build, and tag the commit (for
example `v1.0.1`).

## Version control (Git)

This working copy is not a Git repository yet. To put it under Git:

```powershell
# Install Git for Windows first (https://git-scm.com/download/win)
git init -b main
git add .
git commit -m "Initial import of DrumScoreSheet 1.0.0"
git tag v1.0.0
```

`.gitignore` already excludes `.venv/`, `lilypond-*/`, `build/dist`,
`build/tmp`, `build/output` and `build/tools`, so only sources, translations,
icons, build scripts and the small sample files are committed.

To publish it on GitHub:

```powershell
git remote add origin https://github.com/<your-user>/DrumScoreSheet.git
git push -u origin main
git push origin v1.0.0
```

Pushing a tag `v*` runs the `release` job of
`.github/workflows/build.yml`, which builds the Windows installer (with the
bundled LilyPond), the Linux binary and the macOS zip and attaches them to a
GitHub release. The Windows job downloads LilyPond with
`build\fetch_lilypond.ps1`.
