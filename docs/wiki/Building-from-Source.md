# Building from Source

## Running directly (development)

```bash
git clone https://github.com/EduardoMDSousa/DrumScoreSheet.git
cd DrumScoreSheet

# Install dependencies
sudo apt install python3-pyqt5 python3-pygame pyqt5-dev-tools lilypond

# Run
./run-drumscoresheet.sh
```

`python3-pygame` provides DrumScoreSheet's MIDI playback support. JACK, TiMidity,
Qsynth, and other extra MIDI synthesizer stacks are not required for running
from source.

---

## Running the test suite

```bash
PYTHONPATH=src python3 -m unittest discover -s src/test
```

Expected result: **397 tests, all OK** (3 skipped on platforms without Qt)

---

## Building a standalone Linux binary (PyInstaller)

```bash
# Install build dependencies
pip install pyinstaller

# Build
bash build/build_linux.sh
```

The binary is created at `build/dist/DrumScoreSheet`.

---

## Building a Windows installer (NSIS)

Requires Windows with Python 3.11, NSIS, a portable LilyPond and the packages
in `build/requirements-windows.txt`.

```powershell
pip install -r build/requirements-windows.txt

# Download the portable LilyPond (2.26) into the repository root
.\build\fetch_lilypond.ps1

# Build: PyInstaller + bundled LilyPond + NSIS installer
.\build\build_windows.ps1
```

The installer is created at `build/output/DrumScoreSheet-X.Y.Z.0-setup.exe`.
It contains the PyInstaller build, the 11 fonts and the `lilypond\` folder, and
is per-user (no administrator rights needed).

The build script finds `makensis.exe` in `PATH`, in the usual install folders,
in `%LOCALAPPDATA%\nsis*`, in `build\tools\*` or through the `MAKENSIS`
environment variable. `LILYPOND_DIR` can point at an existing LilyPond folder.

Useful checks on the result:

```powershell
build\dist\DrumScoreSheet\DrumScoreSheet.exe --pyinstaller-test
build\dist\DrumScoreSheet\DrumScoreSheet.exe --check-lilypond
build\dist\DrumScoreSheet\DrumScoreSheet.exe --check-fonts
```

See `BUILDING.md` in the repository root for the full instructions.

---

## Regenerating UI files

If you modify a `.ui` file in Qt Designer:

```bash
pyuic5 src/GUI/archivo.ui -o src/GUI/ui_archivo.py
```

Then restore the `import GUI.DrumScoreSheet_rc` line at the top of the
generated file (see `src/GUI/ui_dbInfo.py` for the pattern) and remove the
plain `import DrumScoreSheet_rc` line that pyuic adds at the end.

---

## Regenerating resource files

If you modify a `.qrc` file:

```bash
pyrcc5 src/GUI/DrumScoreSheet.qrc    -o src/GUI/DrumScoreSheet_rc.py
pyrcc5 src/buttons.qrc         -o src/buttons_rc.py
pyrcc5 src/Widgets/buttons.qrc -o src/Widgets/buttons_rc.py
```

---

## Updating translations

```bash
# Re-extract strings from source
pylupdate5 drumscoresheet.pro

# Translate new strings
linguist src/i18n/drumscoresheet_es.ts

# Compile
lrelease src/i18n/drumscoresheet_en.ts -qm src/i18n/drumscoresheet_en.qm
lrelease src/i18n/drumscoresheet_es.ts -qm src/i18n/drumscoresheet_es.qm
```

---

## GitHub Actions (CI/CD)

Pushing a tag triggers automatic builds and a GitHub Release:

```bash
# Update the version in these two files:
# - VERSION
# - src/DBVersionNum.py

git add VERSION src/DBVersionNum.py
git commit -m "Bump version to 1.0.1"
git tag v1.0.1
git push origin main
git push origin v1.0.1
```

See `docs/publicar-release-github-actions.md` for the full tutorial.
