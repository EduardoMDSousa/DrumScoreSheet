# Command-Line Export

Scores can be exported without opening the window, which is handy for scripts
and batch jobs:

```bash
python3 src/DrumScoreSheet.py --export FORMAT [--output PATH] score.brp
```

On Windows with the installed application:

```powershell
& "$env:LOCALAPPDATA\Programs\DrumScoreSheet\DrumScoreSheet.exe" --export pdf "C:\scores\song.brp"
```

The executable is a windowed program, so it does not print to the console, but
it still writes the files and returns an exit code (`0` on success).

---

## Formats

| `--export` | Result | Notes |
|------------|--------|-------|
| `pdf` | `<name>.pdf` | Uses LilyPond (bundled on Windows) |
| `ps` | `<name>.ps` | Uses LilyPond |
| `png` | `<name>.png` or `<name>-pageN.png` | Uses LilyPond |
| `txt` | `<name>.txt` | ASCII tab |
| `mid` | `<name>.mid` | MIDI file |

`--output` accepts a base name (`--output C:\out\myscore` → `C:\out\myscore.pdf`)
or an existing folder (`--output C:\out\` → `C:\out\<name>.pdf`). Without
`--output` the files are written next to the `.brp` file.

For LilyPond formats the generated `.ly` file is kept next to the output.

---

## Examples

```bash
# PDF next to the score
python3 src/DrumScoreSheet.py --export pdf scores/song.brp

# PNG pages into a folder
python3 src/DrumScoreSheet.py --export png --output build/out scores/song.brp

# MIDI and ASCII tab
python3 src/DrumScoreSheet.py --export mid scores/song.brp
python3 src/DrumScoreSheet.py --export txt scores/song.brp
```

Related diagnostic options: `--check-lilypond` and `--check-fonts` (see
[Installation](Installation.md)).

---

## Transcribing audio

A drum recording can be turned into a `.brp` score without the GUI:

```bash
python3 src/DrumScoreSheet.py --transcribe recording.wav --bpm 120
python3 src/DrumScoreSheet.py --transcribe stem.mp3 --bpm 95 --output mescores/leitura
```

`--output` accepts a `.brp` name, a base name or an existing folder; by default
the score is written next to the audio file. See
[Import Audio](Audio-Import.md) for how the detection works and its limits.
