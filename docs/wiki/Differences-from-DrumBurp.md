# Differences from DrumBurp (this fork)

DrumScoreSheet is a fork of
[DrumBurp](https://github.com/Whatang/DrumBurp) by Michael Thomas, based on the
Python 3 / PyQt5 port maintained by Washington Indacochea Delgado.

This page lists what the fork adds to the original program, so the base
project and the current program can be told apart. Scores can still be shared
between both programs: the `.brp` format is unchanged.

---

## Summary table

| Feature | DrumBurp (upstream) | DrumScoreSheet (this fork) |
|---------|---------------------|----------------------------|
| Score file format | `.brp` | `.brp` (unchanged, interchangeable) |
| Create a score from a MIDI drum track | — | **File → Import MIDI...** |
| Create a score from an audio recording (WAV, MP3, OGG, FLAC) | — | **File → Import Audio...** (experimental) |
| Transcribe audio from the command line | — | `--transcribe AUDIO [--bpm N] [--isolate-percussion]` |
| Export without the GUI | — | `--export pdf|ps|png|txt|mid [--output PATH]` |
| Autosave of unsaved work + crash recovery | — | Recovery copy every 60 s, offered on next start |
| Backup before overwriting a score | — | Keeps the previous version as `<file>.brp.bak` |
| Light / dark / auto theme | light only | **Theme** menu (auto follows the system) |
| Portuguese (Portugal) interface | — | Full **pt_PT** translation, auto-selected on a Portuguese system (plus updated es, de, zh_TW) |
| Fonts for the score editor | must be installed | 11 fonts **bundled** and always available |
| Windows distribution | source + Python required | **Installer with Python, PyQt5, fonts and portable LilyPond** (`lilypond\`), nothing else to install |
| LillyPond detection | manual path / `PATH` | Bundled copy first, then repository folder, `Program Files`, `PATH` |
| Diagnostics | — | `--check-lilypond`, `--check-fonts`, `--pyinstaller-test` |
| Name, icon, splash | DrumBurp | DrumScoreSheet (new icon, icons for the tabs and toolbars) |
| Author signature | — | **(By Ed3DTech)** after the application name in the window titles |
| Unit tests | partial | Extended suite (436 tests) including MIDI/audio import, autosave, CLI export, i18n, themes |
| CI | — | GitHub Actions building the Windows installer, Linux binary and macOS zip |

---

## New in DrumScoreSheet

### Create scores from MIDI files — File → Import MIDI...

Open a Standard MIDI File (`.mid` / `.midi`) such as a drum track exported from
a DAW. The MIDI notes are mapped onto the drum kit (each note head has a
*MIDI Note* setting in the Drum Kit Editor), quantised to a grid (`1/4`, `1/8`,
`1/16` or `1/32`) and split into measures using the MIDI time signature.
Options let you limit the import to the percussion channel (channel 10) and
choose the tempo.

See [Import MIDI](MIDI-Import.md).

### Create scores from audio — File → Import Audio...

*Listen* to a drum recording in **WAV, MP3, OGG or FLAC** and turn it into a
score. The detector uses four frequency bands (kick 30–85 Hz, toms
85–260 Hz, snare 250–2500 Hz, hi-hat/cymbals 6–11 kHz) and can optionally
isolate the percussion first (better on a full mix, slower). The result is a
first draft that you adjust in the editor — the point of the program is to let
you correct what the transcription got wrong.

Command-line equivalent:

```bash
python3 src/DrumScoreSheet.py --transcribe song.wav --bpm 120 [--isolate-percussion]
```

See [Import Audio](Audio-Import.md).

### Export without opening the window

```bash
python3 src/DrumScoreSheet.py --export pdf|ps|png|txt|mid score.brp
```

`pdf`, `ps` and `png` use LilyPond (the bundled one on Windows); `txt` writes
the ASCII tab; `mid` writes a MIDI file. Works from scripts and batch jobs.

See [Command-Line Export](Command-Line-Export.md).

### Autosave, recovery and backups

- While a score has unsaved changes, a recovery copy is written every 60 s and
  offered on the next start after a crash.
- Before overwriting an older score file, the previous version is saved as
  `<file>.brp.bak`.

See [Autosave and Backup](Autosave-and-Backup.md).

### Interface: theme, language, fonts

- **Light / Dark / Auto** theme from the menu; *Auto* follows the system.
- Full **Português (Portugal)** translation, selected automatically on a
  Portuguese system; updated Spanish, German and Traditional Chinese
  translations.
- The 11 fonts used by the score editor are bundled inside the application, so
  the *Fonts* dialog is never empty and scores look the same everywhere.

### Windows installer with everything included

`DrumScoreSheet-<version>-setup.exe` installs a per-user copy into
`%LOCALAPPDATA%\Programs\DrumScoreSheet` containing:

- the application built with PyInstaller (its own **Python** runtime and
  PyQt5), and
- `lilypond\` — the official portable **LilyPond** distribution, which brings
  its own Python, GUILE, fonts and Ghostscript.

PDF/PS/PNG engraving therefore works on a clean machine without installing
Python or LilyPond separately. `DrumScoreSheet.exe --check-lilypond` reports
which LilyPond a build will use.

### Branding

The application name is **DrumScoreSheet** (icons, splash and windows), and the
window titles carry the author signature **(By Ed3DTech)** after the
application name, for example:

```
DrumScoreSheet v1.0.0 - Untitled (By Ed3DTech)
```

---

## What stayed the same

- The `.brp` score file format and all its features (measures, repeats,
  alternate endings, sticking, drum kits, metadata, …).
- Tablature export as ASCII text and via LilyPond.
- MIDI playback of the score.
- The editing model and philosophy of DrumBurp: simple, quick and stupid is
  better than complex, slow and clever.
