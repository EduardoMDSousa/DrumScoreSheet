# DrumScoreSheet

DrumScoreSheet is a simple GUI for creating and editing music notation for
drum kit. It is a fork of [DrumBurp](https://github.com/Whatang/DrumBurp) by
Michael Thomas, based on the Python 3 / PyQt5 port maintained by Washington
Indacochea Delgado.

The original design goal is unchanged: DrumScoreSheet is restricted to writing
*drum* music, and when faced with a choice between additional complexity in a
specific case or speed, simplicity and intuitive interaction in the general
case, the general case wins. Simple, quick and stupid is better than complex,
slow and clever.

DrumScoreSheet will never have a Bagpipes mode.

For each note it cares about:
 - WHICH drum you hit,
 - WHEN you hit it,
 - and HOW you strike it.

Scores are stored in the DrumBurp `.brp` format, so files written by DrumBurp
can be opened and edited directly, and tablature can be exported as ASCII text,
MIDI or as engraved sheet music through LilyPond.

## What this fork adds

The complete list is in
[Differences from DrumBurp](wiki/Differences-from-DrumBurp.md). In short:

- **File → Import MIDI...**: create a score from a MIDI drum track, mapping the
  MIDI notes onto the drum kit and quantising to a grid
  ([manual](wiki/MIDI-Import.md)).
- **File → Import Audio...**: create a score from a **WAV, MP3, OGG or FLAC**
  drum recording, converting it to tablature that you can then fix in the
  editor ([manual](wiki/Audio-Import.md)).
- **Command-line export and transcription**: `--export pdf|ps|png|txt|mid`,
  `--transcribe AUDIO` ([manual](wiki/Command-Line-Export.md)).
- **Autosave and crash recovery**, plus a `<file>.brp.bak` backup before
  overwriting a score ([manual](wiki/Autosave-and-Backup.md)).
- **Light / dark / auto theme** and a full **Português (Portugal)** interface
  translation (selected automatically on a Portuguese system), plus updated
  English, Spanish, German and Traditional Chinese translations.
- A Windows installer that ships **Python, PyQt5, the 11 bundled fonts and a
  portable LilyPond**, so PDF, PostScript and PNG engraving work out of the box
  — no separate Python or LilyPond installation is needed; the LilyPond
  executable is found automatically (bundled copy first, then `Program Files`,
  then `PATH`).
- A new application name and icon, **(By Ed3DTech)** in the window titles, and
  diagnostic command line options (`--check-lilypond`, `--check-fonts`,
  `--pyinstaller-test`).
- Scores keep the DrumBurp `.brp` format, so existing DrumBurp scores can be
  opened and edited directly.

## Documentation

The manual lives in [docs/wiki/Home.md](wiki/Home.md):

- [Installation](wiki/Installation.md)
- [Getting Started](wiki/Getting-Started.md)
- [Lilypond Export](wiki/Lilypond-Export.md)
- [Building from Source](wiki/Building-from-Source.md)
- ... and more in the [manual index](wiki/Home.md).

## Project links

- Repository: <https://github.com/EduardoMDSousa/DrumScoreSheet>
- Issues: <https://github.com/EduardoMDSousa/DrumScoreSheet/issues>
- Releases: <https://github.com/EduardoMDSousa/DrumScoreSheet/releases>
- Wiki: <https://github.com/EduardoMDSousa/DrumScoreSheet/wiki>

## Licence

DrumScoreSheet is free software: you can redistribute it and/or modify it
under the terms of the GNU General Public License as published by the Free
Software Foundation, either version 3 of the License, or (at your option) any
later version.

It is based on DrumBurp, Copyright (C) 2011-16 Michael Thomas, and is
distributed WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See `COPYING.txt` for the
full text of the GNU GPLv3.
