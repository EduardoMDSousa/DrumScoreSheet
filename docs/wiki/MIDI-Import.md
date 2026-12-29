# Import MIDI

**File → Import MIDI...** creates a new score from a Standard MIDI File
(`.mid` / `.midi`), for example a drum track exported from a DAW.

---

## How it works

1. Choose the MIDI file.
2. Pick the options in the dialog:

| Option | Meaning |
|--------|---------|
| **Drum kit** | The default kit used for the new score. The MIDI notes are matched against the *MIDI Note* configured for each note head of that kit (see [Drum Kit Editor](Drum-Kit-Editor.md)). |
| **Quantisation** | Grid used to place the notes: `1/4`, `1/8`, `1/16` (default) or `1/32`. Notes that are not exactly on the grid are moved to the nearest grid position. |
| **Only the percussion channel (channel 10)** | Only MIDI channel 10 is imported (where drum tracks are normally written). If that channel has no notes, all channels are imported. Clear the box to always import every channel. |
| **Tempo (BPM)** | Tempo stored in the score. Leave it on *From MIDI file* to use the tempo of the first tempo event. |

The length of a measure follows the MIDI time signature (4/4 → 4 beats,
3/4 → 3 beats, 6/8 → 3 beats, …). The number of measures is taken from the
last imported note.

The title of the new score is the name of the MIDI file.

---

## Mapping MIDI notes to drums

Each note head of a drum has a **MIDI Note** setting in the Drum Kit Editor.
The importer uses the default note head of each drum first, then the other note
heads, so note 36 becomes the kick, 38 the snare, 42 the closed hi-hat, 46 the
open hi-hat (if that head exists in the kit), 49 the crash, 51 the ride, and so
on.

Notes whose number does not belong to any note head of the kit are skipped and
listed in a message after the import. To bring in extra sounds (for example a
cowbell or a second crash), add the drum and its MIDI note in the
**Drum Kit Editor** and import again.

---

## Related

- [MIDI Playback](MIDI-Playback.md)
- [Import Audio (experimental)](Audio-Import.md)
- [Drum Kit Editor](Drum-Kit-Editor.md)
- [Getting Started](Getting-Started.md)
