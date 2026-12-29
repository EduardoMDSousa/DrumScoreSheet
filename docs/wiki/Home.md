# DrumScoreSheet Manual

Welcome to the DrumScoreSheet manual. DrumScoreSheet is a simple GUI for
creating and editing drum music notation.

DrumScoreSheet is a fork of [DrumBurp](https://github.com/Whatang/DrumBurp) by
Michael Thomas, based on the Python 3 / PyQt5 port maintained by Washington
Indacochea Delgado. It keeps the DrumBurp score file format (`.brp`), so
existing scores can be opened directly.

---

## Pages

- [Differences from DrumBurp](Differences-from-DrumBurp.md)
- [Installation](Installation.md)
- [Getting Started](Getting-Started.md)
- [Score Properties and Metadata](Score-Properties-and-Metadata.md)
- [Measure Counts](Measure-Counts.md)
- [Drum Kit Editor](Drum-Kit-Editor.md)
- [Lilypond Export](Lilypond-Export.md)
- [MIDI Playback](MIDI-Playback.md)
- [Import MIDI](MIDI-Import.md)
- [Import Audio (experimental)](Audio-Import.md)
- [ASCII Export](ASCII-Export.md)
- [Internationalization (i18n)](Internationalization.md)
- [Keyboard Shortcuts](Keyboard-Shortcuts.md)
- [Autosave and Backup](Autosave-and-Backup.md)
- [Command-Line Export](Command-Line-Export.md)
- [Building from Source](Building-from-Source.md)

---

## Quick start (Windows)

1. Run `DrumScoreSheet-<version>-setup.exe` (see the
   [releases page](https://github.com/EduardoMDSousa/DrumScoreSheet/releases)).
2. Start **DrumScoreSheet**.
3. Create a new score: **File → New** (Ctrl+N).
4. Click on a line in the score to add a note.
5. Open the **Lilypond Output** tab and click **Preview** — the bundled
   LilyPond is detected automatically.

The Windows installer already contains Python, PyQt5, the 11 bundled fonts and
a portable LilyPond, so nothing else has to be installed.

## Quick start (from source)

```bash
# Windows
run-drumscoresheet.bat

# Linux / macOS
./run-drumscoresheet.sh
```

---

## Reporting issues

Please open an issue at:
https://github.com/EduardoMDSousa/DrumScoreSheet/issues

---

## Credits

DrumScoreSheet is based on DrumBurp, Copyright 2011-16 Michael Thomas, and on
the Python 3 / PyQt5 port by Washington Indacochea Delgado.
