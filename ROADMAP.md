# DrumScoreSheet Roadmap & Working Memory

This file is the project's working memory. It records what has been done, how
to rebuild and verify the application, and what is still pending, so work can
be resumed quickly after long gaps or interrupted chats.

- Version: `1.0.0` (`VERSION` and `src/DBVersionNum.py` must match)
- Repository: <https://github.com/EduardoMDSousa/DrumScoreSheet>
- Base: fork of [DrumBurp](https://github.com/Whatang/DrumBurp) by Michael Thomas
  (GPLv3; the `.brp` score format is kept compatible)
- Branding: application titles and dialogs carry **(By Ed3DTech)** after the
  application name (see "Branding" below)

## How to resume work

1. Read this file top to bottom.
2. Read `README.md` (what the app does) and `BUILDING.md` (how it is built).
3. Source layout:
   - `src/DrumScoreSheet.py` — entry point (GUI + CLI: `--export`,
     `--transcribe`, `--check-lilypond`, `--check-fonts`, `--pyinstaller-test`,
     `--language`)
   - `src/DBVersion.py` — `APPNAME = "DrumScoreSheet"`, version helpers
   - `src/ProjectInfo.py` — all URLs shown inside the application
   - `src/Data/` — score model, serializer, MIDI/audio import
   - `src/GUI/` — Qt window/dialogs (`DBMainwindow.py` is the main window),
     `DBFonts.py` (bundled fonts), `DBTheme.py` (light/dark/auto theme),
     `DBAutosave.py` (autosave)
   - `src/Notation/` — ASCII export and LilyPond export; `lilypond.py` also
     contains `findLilyPath()` (bundled-first LilyPond detection)
   - `src/i18n/` — Qt `.ts`/`.qm` translations (`en`, `es`, `de`, `zh_TW`,
     `pt_PT`; pt_PT is the default on Portuguese systems)
   - `src/test/` — unit tests (`unittest discover -s src\test`)
   - `build/` — PyInstaller + NSIS build scripts (`build_windows.ps1`,
     `fetch_lilypond.ps1`, `DrumScoreSheet.nsi`), `build/output` holds the
     installer
   - `lilypond-2.26.0/` — portable LilyPond used by the Windows build
4. Run from source: `run-drumscoresheet.bat` (Windows) /
   `./run-drumscoresheet.sh` (Linux/macOS).

## Feature status

- [x] DrumBurp fork renamed to DrumScoreSheet (app name, icons, file names,
  translation contexts).
- [x] `.brp` score format compatibility kept.
- [x] Windows installer with bundled Python (PyInstaller) and bundled portable
  LilyPond (`lilypond\` next to the executable) — no external installs needed.
- [x] Bundled fonts (11) loaded via `GUI/DBFonts.py`; `--check-fonts` verifies
  them.
- [x] LilyPond detection order: bundled folder, repository folder, standard
  Windows install paths, `PATH` (see `README.md`); `--check-lilypond` reports
  the path.
- [x] Portuguese (pt_PT) UI translation, auto-selected on a Portuguese system.
- [x] Light / dark / auto theme (`GUI/DBTheme.py`).
- [x] Autosave + `<file>.brp.bak` backup before overwriting.
- [x] MIDI import (**File → Import MIDI...**), Audio import (**File → Import
  Audio...**, experimental), CLI export (`--export pdf|ps|png|txt|mid`),
  CLI transcription (`--transcribe`).
- [x] Unit tests in `src/test/` (including i18n, theme, autosave, CLI export,
  MIDI/audio import).
- [x] GitHub Actions workflow `.github/workflows/build.yml` (Windows installer
  with LilyPond, Linux binary, macOS zip; downloads LilyPond with
  `build/fetch_lilypond.ps1`).

## Branding (By Ed3DTech)

The watermark is appended **outside** `self.tr(...)` so translations are kept
(no `.ts` changes needed):

- `src/DrumScoreSheet.py` — initial main-window title
  (`DrumScoreSheet v1.0.0 (By Ed3DTech)`)
- `src/GUI/DBMainwindow.py` `updateStatus()` — main-window title with/without a
  file; inserted before the `[*]` modified marker:
  `DrumScoreSheet v1.0.0 - Untitled (By Ed3DTech)[*]`
- `src/GUI/DBStartupDialog.py` — welcome dialog:
  `Bem-vindo ao DrumScoreSheet v1.0.0 (By Ed3DTech)` (pt_PT)
- `src/GUI/DBInfoDialog.py` — About dialog:
  `Informação do DrumScoreSheet v1.0.0 (By Ed3DTech)` (pt_PT)

Do not translate "(By Ed3DTech)"; it is part of the brand.

## Build (Windows)

```powershell
.\build\fetch_lilypond.ps1   # only if lilypond-2.26.0\ is missing
.\build\build_windows.ps1    # PyInstaller + bundled LilyPond + NSIS installer
```

Requires: Python 3.11 venv (`.venv`), `lrelease` (PyQt5 tools), NSIS
(`makensis`, `%LOCALAPPDATA%\nsis*` or `build\tools`). The installer is written
to `build\output\DrumScoreSheet-<version>.0-setup.exe`.

Verify the build:

```powershell
build\dist\DrumScoreSheet\DrumScoreSheet.exe --pyinstaller-test
build\dist\DrumScoreSheet\DrumScoreSheet.exe --check-lilypond
build\dist\DrumScoreSheet\DrumScoreSheet.exe --check-fonts
build\dist\DrumScoreSheet\DrumScoreSheet.exe --export pdf Exemplos\<score>.brp
```

Unit tests:

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m unittest discover -s src\test
```

## Changelog / session log

### 2026-12-29
- Added "(By Ed3DTech)" branding to main window, welcome dialog and About
  dialog titles (translations preserved).
- Created this `ROADMAP.md` working memory.
- Final Windows build produced with bundled LilyPond 2.26.0.
- Documented the differences from DrumBurp (fork features): new
  `docs/wiki/Differences-from-DrumBurp.md`, linked from `docs/wiki/Home.md`,
  `docs/index.md` and `README.md`.
- Repository published on GitHub (EduardoMDSousa/DrumScoreSheet), tag `v1.0.0`.
- Added optional **activation code** protection (machine-bound):
  `src/DBActivation.py`, `src/GUI/QActivationDialog.py`, `build/keygen.py`,
  secret in gitignored `build/activation_secret.txt` (baked at build time into
  gitignored `src/DBActivationSecret.py`), unit tests in
  `src/test/testActivation.py`, documented in `BUILDING.md`. Rebuilt the
  installer (109.7 MB) with protection enabled.
- Added standalone `build/Keygen.exe` (PyInstaller, reads
  `activation_secret.txt` from its folder) and fixed `Run-Keygen.bat`
  (it pointed to `src\keygen.py` instead of `build\keygen.py`).
- Replaced the console keygen with a small GUI (`build/keygen_gui.py` →
  `build/Keygen.exe`): paste the computer code, click *Generate activation
  code*, the window stays open and has a *Copy activation code* button.
- Added **(By Ed3DTech)** to the exported output: LilyPond tagline
  (`Score created using DrumScoreSheet X.Y.Z (By Ed3DTech), engraved with…`)
  and ASCII export header/footer (`Tabbed with DrumScoreSheet (By Ed3DTech),
  a drum tab editor`); updated `testAsciiExport.py` and the score hash test.
- GitHub Actions: the Windows build now reads the `DSS_ACTIVATION_SECRET`
  repository secret (Settings → Secrets and variables → Actions) and writes
  it to `build/activation_secret.txt` before packaging (step *Configure
  activation code*). Without the secret the CI installer is unprotected.
- GitHub Actions: the `release` job no longer depends on the macOS job
  (`needs: [test_windows, test_linux]`, macOS artifact `continue-on-error`,
  `fail_on_unmatched_files: false`). Reason: `brew install qt` fails on the
  `macos-15-intel` runner — Homebrew no longer builds bottles for macOS
  Intel. Windows + Linux assets are published; the macOS zip is skipped.
- Release `v1.0.0` published by CI (`DrumScoreSheet 1.0.0`) with
  `DrumScoreSheet-1.0.0.0-setup.exe` and the Linux `DrumScoreSheet` binary.
- Installing codes: activation stored in QSettings under
  `HKCU\Software\Whatang Software\DrumScoreSheet\Activation` (`Code`); delete
  that subkey to make the app ask again.

## Pending / next steps

- [ ] Fix the macOS build: replace `brew install qt` (no longer available for
  Intel macOS runners) with another source of `lrelease` (e.g. `aqtinstall`)
  or switch to an arm64 runner — then the macOS zip can be added to the
  release again.
- [ ] Add a short release description on GitHub (the release body is empty).
- [ ] Manual check: audio transcription quality tweaks on busy mixes
  (`--isolate-percussion`).
- [ ] Consider adding the manual page for the new CLI options if not already
  documented in `docs/wiki/Command-Line-Export.md`.
- [ ] Keep `VERSION` and `src/DBVersionNum.py` in sync on every release.
