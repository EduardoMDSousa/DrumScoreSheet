# DrumScoreSheet

DrumScoreSheet is a drum notation editor for writing and engraving drum scores.
It is a fork of [DrumBurp](https://github.com/Whatang/DrumBurp) by Michael
Thomas, released under the GNU GPLv3. It keeps the DrumBurp score file format
(`.brp`), so existing DrumBurp scores can be opened and edited directly.

The main difference from upstream DrumBurp is the Windows distribution: the
installer ships **Python** (through PyInstaller) and a **portable LilyPond**
inside the application folder, so PDF/PS/PNG engraving works on a clean machine
without installing Python or LilyPond separately. The 11 fonts used by the
score editor are bundled as well.

The interface is available in **Português (Portugal)**, English, Español,
Deutsch and 繁體中文; the Portuguese translation is selected automatically on a
Portuguese system (see `docs/wiki/Internationalization.md`).

Scores can also be created from a MIDI drum track: **File → Import MIDI...**
maps the MIDI note numbers to the drum kit (kick, snare, hi-hat, …), quantises
them to a grid and splits them into measures (see `docs/wiki/MIDI-Import.md`).
**File → Import Audio...** does the same from a WAV/MP3/OGG/FLAC drum recording
(experimental, see `docs/wiki/Audio-Import.md`).

Unsaved work is autosaved every minute and offered for recovery on the next
start, and the previous version of a score is kept as `<file>.brp.bak` before
overwriting (`docs/wiki/Autosave-and-Backup.md`). Scores can be exported
without the GUI: `DrumScoreSheet --export pdf|ps|png|txt|mid score.brp`
(`docs/wiki/Command-Line-Export.md`).

## What is different from DrumBurp

DrumScoreSheet keeps the DrumBurp score format (`.brp`) and editing model, and
adds:

- **File → Import MIDI...** — create a score from a MIDI drum track
  ([manual](docs/wiki/MIDI-Import.md)).
- **File → Import Audio...** — create a score from a **WAV, MP3, OGG or FLAC**
  drum recording and edit the transcription
  ([manual](docs/wiki/Audio-Import.md)).
- **Command-line tools** — `--export pdf|ps|png|txt|mid`, `--transcribe AUDIO`,
  `--check-lilypond`, `--check-fonts` ([manual](docs/wiki/Command-Line-Export.md)).
- **Autosave, crash recovery and `<file>.brp.bak` backups**
  ([manual](docs/wiki/Autosave-and-Backup.md)).
- **Light / dark / auto theme**, a full **Português (Portugal)** translation
  (auto-selected on Portuguese systems) and updated es/de/zh_TW translations.
- **Windows installer with Python, PyQt5, the 11 bundled fonts and portable
  LilyPond** — nothing else needs to be installed.
- New name, icon and the **(By Ed3DTech)** signature in the window titles.

The complete comparison is in
[docs/wiki/Differences-from-DrumBurp.md](docs/wiki/Differences-from-DrumBurp.md).

## Links

| What | Where |
|------|-------|
| Repository | <https://github.com/EduardoMDSousa/DrumScoreSheet> |
| Manual | [docs/wiki/Home.md](docs/wiki/Home.md) (also opened by **Help → Online Manual**) |
| Issues | <https://github.com/EduardoMDSousa/DrumScoreSheet/issues> |
| Releases | <https://github.com/EduardoMDSousa/DrumScoreSheet/releases> |

All links shown inside the application (manual, About dialog, update check)
are defined in one place: [`src/ProjectInfo.py`](src/ProjectInfo.py).

## Installing on Windows

1. Run `DrumScoreSheet-<version>-setup.exe` (see `build\output`).
2. The installer is per-user: it installs into
   `%LOCALAPPDATA%\Programs\DrumScoreSheet` and does not need administrator
   rights. It creates Start Menu and Desktop shortcuts and registers an
   uninstaller in *Settings → Apps*.
3. Start **DrumScoreSheet** and open the *Lilypond Output* tab. The bundled
   LilyPond (`DrumScoreSheet\lilypond\bin\lilypond.exe`) is detected
   automatically; no path has to be configured.

The bundled LilyPond is the official portable Windows distribution, which
includes its own Python interpreter, fonts and Ghostscript.

## LilyPond detection order

`src/Notation/lilypond.py` looks for LilyPond in this order:

1. A `lilypond` (or `lilypond-*`) folder next to the application executable
   (or in the PyInstaller data folder) — the bundled copy.
2. For source checkouts, a `lilypond`/`lilypond-*` folder in the repository
   root.
3. On Windows, `C:\Program Files\Lilypond\usr\bin\lilypond.exe`,
   `C:\Program Files (x86)\Lilypond\usr\bin\lilypond.exe` and `lilypond.exe`
   on `PATH`.
4. On Linux, `lilypond` on `PATH`.

A path chosen manually with the *Path* button in the *Lilypond Output* tab is
saved in the settings and used as long as the file still exists.

To check which LilyPond a build would use:

```
DrumScoreSheet.exe --check-lilypond [FILE]
```

The exit code is `0` when a LilyPond was found and `1` otherwise; the path is
printed and, when `FILE` is given, written to that file.

## Running from source

```bat
run-drumscoresheet.bat
```

```bash
./run-drumscoresheet.sh        # Linux / macOS
```

or, after installing the dependencies (`PyQt5`, `PyQt5-sip`, `pygame`):

```bash
python3 src/DrumScoreSheet.py
```

## Building

See [BUILDING.md](BUILDING.md). In short, on Windows:

```powershell
.\build\fetch_lilypond.ps1      # downloads the portable LilyPond 2.26.0
.\build\build_windows.ps1       # PyInstaller + bundled LilyPond + NSIS installer
```

The installer is written to `build\output`.

## Licence

DrumScoreSheet is released under the GNU GPLv3 (see `COPYING.txt`). It is based
on DrumBurp, Copyright 2011-16 Michael Thomas. The bundled LilyPond is released
under the GNU GPLv3 by its authors and is redistributed unmodified.
