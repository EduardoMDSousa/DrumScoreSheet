# Import Audio (experimental)

**File → Import Audio...** creates a score by *listening* to a drum recording
(WAV, MP3, OGG or FLAC). It is a light-weight onset detector — not a
machine-learning transcription system — so treat the result as a first draft
that you edit in the score editor.

---

## Recommended workflow

The detector listens for hits in four frequency bands:

| Drum | Band | MIDI notes produced |
|------|------|---------------------|
| Kick | 30–85 Hz | 36 (Bass Drum) |
| Toms | 85–260 Hz | by pitch: 41 F2, 43 F1, 45 T4, 47 T3, 48 T2, 50 T1 |
| Snare | 250–2500 Hz | 38 |
| Hi-hat / cymbal | 6–11 kHz | 42 Hi-hat (short), 51 Ride (rings 0.2–0.6 s), 49 Crash (rings > 0.6 s) |

All of those notes exist in the **Drumtabber.com** default kit, which is the kit
preselected in the *New Score* and import dialogs (it has C1/C2, Rd, HH,
T1–T4, F1/F2, SD, B1/B2 and Hf).

What can and cannot be told apart from the audio:

| Kit lane | Detected? |
|----------|-----------|
| Kick, Snare, Hi-hat | Yes, reliably |
| Toms (up to 6 pitches) | Yes, by measuring the pitch of the hit — exact mapping depends on how your kit is tuned |
| Crash vs Ride | Approximate, from how long the cymbal rings |
| C1 vs C2, B1 vs B2 | No — both crashes become C1, both bass drums become B2 |
| Hi-hat foot (Hf) | No — a foot "chick" looks like a soft hi-hat |

That works well on:

- a **drum-only recording** (electronic kit, single-mic drum take), or
- a **drum stem** separated from the mix (Spleeter, Demucs, Moise, or a DAW).

On a **full mix** (vocals, guitars, bass) the detector picks up other
instruments and the result is rough — use it only as a starting sketch, tick
**Isolate percussion**, or import a drum stem instead.

---

## Options

| Option | Meaning |
|--------|---------|
| **Drum kit** | Kit of the new score; the detected MIDI notes are mapped like in [Import MIDI](MIDI-Import.md). |
| **Quantisation** | Grid used to place the hits: `1/4`, `1/8`, `1/16` (default) or `1/32`. |
| **Tempo (BPM)** | The tempo of the recording. Click **Detect from audio** to estimate it automatically (the octave of a tempo is ambiguous: if the score is at half/double speed, type the value by hand). |
| **Beats per measure** | Time signature numerator, e.g. 4 for 4/4, 3 for 3/4 or 6/8. |
| **Detection sensitivity** | 1–10 (default 5). Higher values find quieter hits but also add false ones. |
| **Isolate percussion** | Applies a harmonic/percussive mask (HPSS) to the snare and hi-hat bands, which removes sustained instruments (guitars, vocals, pads) before detection. Costs a few extra seconds. |

The transcription runs in a background thread: a progress window shows the
current stage and can be cancelled at any time.

---

## How it works

1. The audio is decoded to mono at 22 kHz (WAV natively; MP3/OGG/FLAC with
   `pygame`/SDL_mixer).
2. A short-time Fourier transform (1024-sample window, 256-sample hop) is
   computed with `numpy`; one frame of silence is added in front so a hit at
   time 0 is seen as a rise from silence.
3. If **Isolate percussion** is on, the snare and hi-hat bins are multiplied
   by the HPSS percussive mask `P²/(H²+P²)` (median along time = harmonic,
   median along frequency = percussive). Kick and tom are left untouched
   because their bodies are tonal too.
4. The **spectral flux** (positive rise of the L2 band energy) is measured in
   each band. All bands share one scale, so a band that only picks up bleed
   from another drum stays below its floor (kick 0.10, tom 0.30, snare 0.12,
   hi-hat 0.10 of the strongest rise).
5. Peaks above the larger of that floor and 1.5 × the local median become
   onsets (at least 60 ms apart). At each peak the bands are compared so that
   a snare is not reported as a hi-hat, a tom is not reported as a kick, etc.
6. A high-frequency hit that is still ringing 0.2 s later (and has no other
   hi-hat peak in between) becomes a **crash** instead of a hi-hat.
7. **Detect from audio** autocorrelates the summed flux envelope and picks the
   strongest periodicity between 60 and 200 bpm, with a mild prior centred on
   120 bpm to resolve the octave ambiguity.
8. Onsets are converted to beats with the chosen BPM, quantised to the grid
   and mapped to the drum kit exactly like a MIDI import.

A 6½-minute MP3 takes about 1–3 seconds to analyse (5–10 s with
**Isolate percussion**).

---

## Tips

- If the score has too many hi-hats, lower **Detection sensitivity**.
- If beats are shifted by half a beat, the BPM is probably wrong — try
  half/double tempo or check the time signature.
- Toms are assigned to T1–T4/F1–F2 by their measured pitch; if your kit is
  tuned differently, move the hits to another tom (or change the whole line)
  after the import.
- After transcribing, add fills and accents by hand: the detector only reports
  amplitude changes, not dynamics or stickings.
- To get a drum stem without installing anything extra, use a web/desktop
  separator (Demucs, Spleeter, Moise, or the stem export of a DAW) once, then
  import the `drums` stem.

---

## Related

- [Import MIDI](MIDI-Import.md)
- [Drum Kit Editor](Drum-Kit-Editor.md)
- [Getting Started](Getting-Started.md)
