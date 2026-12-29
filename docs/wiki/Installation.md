# Installation

## Windows (recommended)

Download `DrumScoreSheet-<version>-setup.exe` from the
[releases page](https://github.com/EduardoMDSousa/DrumScoreSheet/releases) and
run it.

The installer is **per-user**: it installs into
`%LOCALAPPDATA%\Programs\DrumScoreSheet`, does not need administrator rights,
creates Start Menu and Desktop shortcuts and registers an uninstaller in
*Settings → Apps*.

Everything the application needs is inside the installed folder:

| Folder | Contents |
|--------|----------|
| `DrumScoreSheet.exe` + `_internal\` | The application, Python, PyQt5 and the 11 bundled fonts |
| `lilypond\` | Portable LilyPond 2.26 (its own Python, GUILE, fonts and Ghostscript) |

So PDF / PostScript / PNG engraving works immediately after installation —
there is no separate Python or LilyPond to install.

Silent installation (for scripts):

```powershell
DrumScoreSheet-1.0.0.0-setup.exe /S /D=C:\Tools\DrumScoreSheet
```

Uninstall with `uninstall.exe` in the installation folder, or from
*Settings → Apps*.

### Command line options

| Option | Purpose |
|--------|---------|
| `--export FORMAT [--output PATH]` | Export the given score (`pdf`, `ps`, `png`, `txt`, `mid`) and exit — see [Command-Line Export](Command-Line-Export.md). |
| `--transcribe AUDIO [--bpm N] [--output PATH]` | Transcribe a WAV/MP3/OGG/FLAC drum recording to a `.brp` score (experimental). |
| `--check-lilypond [FILE]` | Print the LilyPond executable that would be used and exit (exit code 0 = found). The path is also written to `FILE` when given. |
| `--check-fonts [FILE]` | Print the bundled fonts that were loaded and exit (exit code 0 = all loaded). |
| `--pyinstaller-test` | Exit immediately; used to check that the packaged application starts. |
| `--language <code>` | Force a UI language for this run (`en`, `es`, `de`, `zh_TW`). |
| `--virgin` | Always show the welcome dialog and ignore the saved state. |

## Running from source

Needs Python 3.11 with `PyQt5`, `PyQt5-sip` and `pygame`.

```bat
:: Windows
run-drumscoresheet.bat
```

```bash
# Linux / macOS
./run-drumscoresheet.sh
```

Or directly:

```bash
export PYTHONPATH="$PWD/src"
python3 src/DrumScoreSheet.py
```

### Dependencies on Debian / Ubuntu

```bash
sudo apt install python3-pyqt5 python3-pygame pyqt5-dev-tools lilypond
```

On Linux LilyPond is not bundled; install it with the distribution package
manager (`sudo apt install lilypond`) or put a `lilypond` folder (containing
`bin/lilypond`) next to the application.

## Where settings are stored

| Platform | Location |
|----------|----------|
| Windows | Registry `HKEY_CURRENT_USER\Software\Whatang Software\DrumScoreSheet` |
| Linux | `~/.config/Whatang Software/DrumScoreSheet.conf` |

The settings include the recent files, the window geometry, the colour scheme,
the chosen language and the LilyPond path (detected automatically on first
start).
