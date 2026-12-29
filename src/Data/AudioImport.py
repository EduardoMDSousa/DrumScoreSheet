# Copyright 2026 DrumScoreSheet contributors
#
# This file is part of DrumScoreSheet.
#
# DrumScoreSheet is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# DrumScoreSheet is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with DrumScoreSheet.  If not, see <http://www.gnu.org/licenses/>.
'''Transcribe a drum recording (WAV, MP3, OGG, FLAC) into note events.

This is a light-weight onset detector, not a machine-learning transcription
system: the audio is decoded to mono, transformed with a short-time Fourier
transform and the spectral flux is measured in three frequency bands (kick,
snare and hi-hat/cymbals). Prominent peaks in each band become notes that are
quantised to a grid and mapped onto the drum kit exactly like the MIDI
importer does.

It works best on an isolated drum recording (for example a drum stem separated
from a mix). On a full mix the result is a starting point that will need
editing.
'''

import os
import wave

import numpy as np

from Data import MidiImport


class AudioImportError(Exception):
    '''Raised when a file cannot be decoded or no drum hits are found.'''


#: Sample rate used for the analysis.
ANALYSIS_SR = 22050

#: Short-time Fourier transform parameters (about 46 ms frames, 11.6 ms hop).
FRAME_SIZE = 1024
HOP_SIZE = 256

#: Minimum time between two hits of the same drum (seconds).
MIN_GAP_SECONDS = 0.06

#: Frequency bands (Hz) used for each drum.
BAND_KICK = (30, 85)
BAND_TOM = (85, 260)
BAND_SNARE = (250, 2500)
BAND_HIHAT = (6000, 11000)

_ALL_BANDS = (BAND_KICK, BAND_TOM, BAND_SNARE, BAND_HIHAT)

#: MIDI note numbers produced for each detected drum.
MIDI_KICK = 36
MIDI_SNARE = 38
MIDI_HIHAT = 42
MIDI_CRASH = 49
MIDI_RIDE = 51
MIDI_TOM = 47

#: Tom pitch -> General MIDI note (boundaries in Hz, lowest first).
#: 41 Low Floor Tom, 43 High Floor Tom, 45 Low Tom, 47 Low-Mid Tom,
#: 48 Hi-Mid Tom, 50 High Tom.
TOM_PITCH_NOTES = ((95.0, 41), (115.0, 43), (140.0, 45), (165.0, 47),
                   (195.0, 48))
MIDI_TOM_HIGH = 50

#: A high-frequency hit that is still ringing after this long is a cymbal.
CYMBAL_DECAY_SECONDS = 0.20

#: A cymbal still ringing after this long is a crash, otherwise a ride.
CRASH_DECAY_SECONDS = 0.60

#: Minimum share of the strongest band rise needed by each band. The tom band
#: needs more because a kick bleeds into it.
_FLOOR_SHARE = {MIDI_KICK: 0.10, MIDI_TOM: 0.30, MIDI_SNARE: 0.12,
                MIDI_HIHAT: 0.10}

#: Calibration of the onset time reported for a frame (seconds).
_ONSET_LEAD = 0.0015

#: Supported file extensions.
SUPPORTED_EXTENSIONS = (".wav", ".mp3", ".ogg", ".flac")


class TranscriptionCancelled(AudioImportError):
    '''Raised when the caller asks to stop a running transcription.'''


def _report(progress, stage, percent):
    '''Notify a progress callback; abort when it returns False.'''
    if progress is not None and progress(stage, percent) is False:
        raise TranscriptionCancelled("Transcription cancelled")


def _readWav(filename):
    '''Read a PCM WAV file and return (mono float array, sample rate).'''
    try:
        with wave.open(filename, "rb") as handle:
            channels = handle.getnchannels()
            width = handle.getsampwidth()
            sampleRate = handle.getframerate()
            raw = handle.readframes(handle.getnframes())
    except (wave.Error, OSError) as exc:
        raise AudioImportError(str(exc))
    if not raw:
        raise AudioImportError("The audio file is empty.")
    if width == 1:
        data = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32)
                - 128.0) / 128.0
    elif width == 2:
        data = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    elif width == 3:
        triples = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        values = (triples[:, 0].astype(np.int32)
                  | (triples[:, 1].astype(np.int32) << 8)
                  | (triples[:, 2].astype(np.int32) << 16))
        values = np.where(values >= 0x800000, values - 0x1000000, values)
        data = values.astype(np.float32) / 8388608.0
    elif width == 4:
        data = np.frombuffer(raw, dtype="<i4").astype(np.float32) / 2147483648.0
    else:
        raise AudioImportError("Unsupported WAV sample size: %d bytes" % width)
    if channels and channels > 1:
        data = data.reshape(-1, channels).mean(axis=1)
    return data, sampleRate


def _readWithPygame(filename):
    '''Decode MP3/OGG/FLAC using pygame (SDL_mixer).'''
    try:
        import pygame
    except ImportError:
        raise AudioImportError("pygame is needed to decode this audio format.")
    mixer = pygame.mixer
    if not mixer.get_init():
        try:
            mixer.init(frequency=ANALYSIS_SR, size=-16, channels=1)
        except Exception as exc:
            raise AudioImportError(str(exc))
    current = mixer.get_init()
    if not current:
        raise AudioImportError("The audio mixer could not be initialised.")
    sampleRate, size, channels = current
    try:
        sound = mixer.Sound(filename)
    except Exception as exc:
        raise AudioImportError(str(exc))
    raw = sound.get_raw()
    if not raw:
        raise AudioImportError("The audio file is empty.")
    if size in (-16, 16):
        data = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    elif size == 8:
        data = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32)
                - 128.0) / 128.0
    elif size == 32:
        data = np.frombuffer(raw, dtype="<i4").astype(np.float32) / 2147483648.0
    else:
        raise AudioImportError("Unsupported mixer format: %s" % str(size))
    if channels and channels > 1:
        data = data.reshape(-1, channels).mean(axis=1)
    return data, sampleRate


def _resample(signal, sampleRate, targetRate):
    '''Linear resampling to *targetRate*.'''
    if sampleRate == targetRate or len(signal) == 0:
        return signal
    duration = len(signal) / float(sampleRate)
    count = max(1, int(round(duration * targetRate)))
    oldTimes = np.linspace(0.0, duration, len(signal), endpoint=False)
    newTimes = np.linspace(0.0, duration, count, endpoint=False)
    return np.interp(newTimes, oldTimes, signal).astype(np.float32)


def decodeAudio(filename, targetRate=ANALYSIS_SR):
    '''Decode an audio file to a mono float array at the analysis rate.'''
    extension = os.path.splitext(filename)[1].lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise AudioImportError("Unsupported audio type: %s" % extension)
    if not os.path.exists(filename):
        raise AudioImportError("Audio file not found: %s" % filename)
    if extension == ".wav":
        signal, sampleRate = _readWav(filename)
    else:
        signal, sampleRate = _readWithPygame(filename)
    signal = _resample(signal, sampleRate, targetRate)
    return signal.astype(np.float32), targetRate


def _magnitudeSpectrum(signal, frameSize=FRAME_SIZE, hopSize=HOP_SIZE):
    '''Return the magnitude spectrogram (frames x frequency bins).'''
    if len(signal) < frameSize:
        signal = np.pad(signal, (0, frameSize - len(signal)))
    count = 1 + (len(signal) - frameSize) // hopSize
    offsets = hopSize * np.arange(count)[:, None]
    frames = signal[offsets + np.arange(frameSize)[None, :]]
    window = np.hanning(frameSize).astype(np.float32)
    return np.abs(np.fft.rfft(frames * window, axis=1)).astype(np.float32)


def _normalise(flux):
    '''Scale a flux curve so that its strongest peak is 1.'''
    peak = float(flux.max()) if flux.size else 0.0
    if peak <= 0.0:
        return flux
    return flux / peak


def _peakIndices(flux, floor, minGapFrames):
    '''Indices of the flux peaks above *floor* separated by minGapFrames.

    *flux* must already be normalised (its maximum is 1). The threshold is the
    larger of *floor* and a multiple of the local median, so that bands which
    are continuously loud (e.g. a distorted mix) do not flood with hits.
    '''
    if flux.size < 3 or flux.max() <= 0.0:
        return []
    width = int(round(1.5 * ANALYSIS_SR / HOP_SIZE)) | 1
    padding = width // 2
    padded = np.pad(flux, (padding, padding), mode="constant")
    windows = np.lib.stride_tricks.sliding_window_view(padded, width)
    localMedian = np.median(windows, axis=1)
    level = np.maximum(floor, 1.5 * localMedian)
    paddedFlux = np.concatenate(([0.0], flux, [0.0]))
    candidates = np.where((flux >= paddedFlux[:-2])
                          & (flux > paddedFlux[2:])
                          & (flux > level))[0]
    chosen = []
    for index in sorted(candidates, key=lambda i: -flux[i]):
        if all(abs(int(index) - other) >= minGapFrames for other in chosen):
            chosen.append(int(index))
    chosen.sort()
    return chosen


def _smooth(values, width=3):
    '''Small moving average to even out frame-to-frame noise.'''
    if values.size < width:
        return values
    kernel = np.ones(width, dtype=np.float32) / float(width)
    return np.convolve(values, kernel, mode="same").astype(np.float32)


def _bandFluxes(magnitudes, frequencies, bands):
    '''Positive energy change (spectral flux) inside each frequency band.

    All bands share one scale: the strongest rise of any band is 1. Because
    the per-band energy is an L2 norm of the spectrum, the values of the
    different bands are directly comparable, so a band that only picks up
    bleed from another drum stays below its detection floor.
    '''
    raws = []
    for energy in _bandTracks(magnitudes, frequencies, bands):
        flux = np.zeros(energy.shape[0], dtype=np.float32)
        flux[1:] = np.maximum(0.0, energy[1:] - energy[:-1])
        raws.append(flux)
    peak = max([float(flux.max()) for flux in raws] or [0.0])
    if peak <= 0.0:
        return raws
    return [(flux / peak).astype(np.float32) for flux in raws]


def _bandEnergy(magnitudes, frequencies, band):
    '''Spectral magnitude (L2 norm) inside a frequency band per frame.'''
    mask = (frequencies >= band[0]) & (frequencies <= band[1])
    if not mask.any():
        return np.zeros(magnitudes.shape[0], dtype=np.float32)
    block = magnitudes[:, mask]
    return np.sqrt((block * block).sum(axis=1)).astype(np.float32)


def _bandTracks(magnitudes, frequencies, bands):
    '''Smoothed energy track for every band.'''
    return [_smooth(_bandEnergy(magnitudes, frequencies, band))
            for band in bands]


def _medianFilterAlong(matrix, width, axis):
    '''Median filter of *matrix* along *axis* (chunked to bound memory).'''
    half = width // 2
    rows = matrix.shape[0]
    out = np.empty_like(matrix)
    chunk = 256
    if axis == 0:
        padded = np.pad(matrix, ((half, half), (0, 0)), mode="constant")
        for start in range(0, rows, chunk):
            end = min(rows, start + chunk)
            window = np.lib.stride_tricks.sliding_window_view(
                padded[start:end + width - 1], width, axis=0)
            out[start:end] = np.median(window, axis=-1)
    else:
        padded = np.pad(matrix, ((0, 0), (half, half)), mode="constant")
        for start in range(0, rows, chunk):
            end = min(rows, start + chunk)
            window = np.lib.stride_tricks.sliding_window_view(
                padded[start:end], width, axis=1)
            out[start:end] = np.median(window, axis=-1)
    return out


def _percussiveMask(magnitudes, frameWidth=9, frequencyWidth=11):
    '''Soft percussive mask (HPSS): keeps short broadband hits, drops tones.

    Based on Fitzgerald, "Harmonic/Percussive Separation using Median
    Filtering" (DAFx 2010): the harmonic estimate is the median along time,
    the percussive estimate the median along frequency, and the mask is
    P^2 / (H^2 + P^2).
    '''
    harmonic = _medianFilterAlong(magnitudes, frameWidth, axis=0)
    percussive = _medianFilterAlong(magnitudes, frequencyWidth, axis=1)
    numerator = percussive * percussive
    denominator = harmonic * harmonic + numerator + 1e-10
    return (numerator / denominator).astype(np.float32)


def _dominantFrequency(magnitudes, frequencies, index, low=60.0, high=280.0):
    '''Dominant frequency (Hz) of the hit at *index*, with interpolation.'''
    block = magnitudes[index + 1:index + 5]
    if block.shape[0] == 0:
        return None
    spectrum = block.mean(axis=0)
    mask = (frequencies >= low) & (frequencies <= high)
    if not mask.any():
        return None
    values = spectrum[mask]
    freqs = frequencies[mask]
    peak = int(np.argmax(values))
    if 0 < peak < values.size - 1:
        left = float(values[peak - 1])
        mid = float(values[peak])
        right = float(values[peak + 1])
        denom = left - 2.0 * mid + right
        if abs(denom) > 1e-12:
            delta = 0.5 * (left - right) / denom
            step = float(freqs[1] - freqs[0]) if freqs.size > 1 else 0.0
            return float(freqs[peak]) + delta * step
    return float(freqs[peak])


def _tomNote(magnitudes, frequencies, index):
    '''MIDI note of a tom, chosen from its pitch (General MIDI map).'''
    frequency = _dominantFrequency(magnitudes, frequencies, index)
    if frequency is None:
        return MIDI_TOM
    for limit, note in TOM_PITCH_NOTES:
        if frequency < limit:
            return note
    return MIDI_TOM_HIGH


def _classifyCymbal(energy, index, sampleRate, nextPeakIndex=None):
    '''Return MIDI_HIHAT, MIDI_RIDE or MIDI_CRASH for a high frequency hit.'''
    stepShort = int(round(CYMBAL_DECAY_SECONDS * sampleRate / HOP_SIZE))
    stepLong = int(round(CRASH_DECAY_SECONDS * sampleRate / HOP_SIZE))
    endShort = index + stepShort
    if endShort >= len(energy):
        return MIDI_HIHAT
    if nextPeakIndex is not None and nextPeakIndex - index < stepShort:
        return MIDI_HIHAT
    peak = float(energy[index:index + 3].max())
    if peak <= 0.0 or float(energy[endShort]) <= 0.45 * peak:
        return MIDI_HIHAT
    endLong = index + stepLong
    if endLong < len(energy):
        if (nextPeakIndex is None
                or nextPeakIndex - index >= stepLong) and \
                float(energy[endLong]) > 0.2 * peak:
            return MIDI_CRASH
    return MIDI_RIDE


def _timeAt(index, sampleRate):
    '''Seconds for a frame index, compensating the analysis window delay.

    The signal is padded with one frame of silence (see transcribe), so the
    centre of frame *index* sits at index*hop - frame/2 in the original
    signal.
    '''
    seconds = (index * HOP_SIZE - FRAME_SIZE * 0.5) / float(sampleRate)
    return max(0.0, seconds + _ONSET_LEAD)


def _analyse(filename, sensitivity=1.0, isolatePercussion=False,
             progress=None):
    '''Decode and analyse an audio file.

    Returns (magnitudes, fluxes, hihatEnergy, sampleRate).
    '''
    signal, sampleRate = decodeAudio(filename)
    _report(progress, "decode", 20)
    # One frame of silence in front so that a hit at the very start of the
    # file is seen as a rise from silence inside a full analysis window.
    signal = np.concatenate((np.zeros(FRAME_SIZE, dtype=np.float32), signal))
    magnitudes = _magnitudeSpectrum(signal)
    _report(progress, "spectrum", 50)
    frequencies = np.fft.rfftfreq(FRAME_SIZE, 1.0 / sampleRate)
    if isolatePercussion:
        # Only the snare and hi-hat bands are masked: the kick and tom bodies
        # are tonal, so a percussive mask would remove them as well.
        mask = _percussiveMask(magnitudes)
        masked = magnitudes.copy()
        for band in (BAND_SNARE, BAND_HIHAT):
            binMask = (frequencies >= band[0]) & (frequencies <= band[1])
            masked[:, binMask] *= mask[:, binMask]
        magnitudes = masked
    _report(progress, "percussion", 70)
    fluxes = _bandFluxes(magnitudes, frequencies, _ALL_BANDS)
    hihatEnergy = _smooth(_bandEnergy(magnitudes, frequencies, BAND_HIHAT))
    _report(progress, "bands", 85)
    return magnitudes, fluxes, hihatEnergy, sampleRate


def transcribe(filename, sensitivity=1.0, isolatePercussion=False,
               progress=None):
    '''Detect drum hits in an audio file.

    sensitivity: 1.0 is the default; higher values detect more (quieter)
    hits, lower values only the prominent ones.
    isolatePercussion: apply a percussive/harmonic mask to the spectrum first
    (helps on a full mix, costs a few seconds per song).
    progress: optional callable(stageText, percent) that may return False to
    cancel the transcription.

    Returns a sorted list of (timeSeconds, midiNote) tuples.
    '''
    magnitudes, fluxes, hihatEnergy, sampleRate = _analyse(
        filename, sensitivity=sensitivity,
        isolatePercussion=isolatePercussion, progress=progress)
    frequencies = np.fft.rfftfreq(FRAME_SIZE, 1.0 / sampleRate)
    kick, tom, snare, hihat = fluxes
    sensitivity = max(0.1, float(sensitivity))
    scale = 1.0 / sensitivity
    minGapFrames = max(1, int(round(MIN_GAP_SECONDS * sampleRate / HOP_SIZE)))
    events = []
    for index in _peakIndices(kick, _FLOOR_SHARE[MIDI_KICK] * scale,
                              minGapFrames):
        # A drum in the tom band has a low mid rumble as well: at a tom the
        # rise of the kick band is much smaller than the rise of the tom band.
        if (kick[index] >= 2.0 * tom[index]
                and kick[index] >= 0.5 * snare[index]):
            events.append((_timeAt(index, sampleRate), MIDI_KICK))
    for index in _peakIndices(tom, _FLOOR_SHARE[MIDI_TOM] * scale,
                              minGapFrames):
        if (tom[index] >= 1.5 * kick[index]
                and tom[index] >= 1.0 * snare[index]):
            note = _tomNote(magnitudes, frequencies, index)
            events.append((_timeAt(index, sampleRate), note))
    for index in _peakIndices(snare, _FLOOR_SHARE[MIDI_SNARE] * scale,
                              minGapFrames):
        # A hi-hat, tom or kick alone should not be reported as a snare.
        if (snare[index] >= 0.25 * kick[index]
                and snare[index] >= 0.5 * hihat[index]
                and snare[index] >= 0.5 * tom[index]):
            events.append((_timeAt(index, sampleRate), MIDI_SNARE))
    hihatPeaks = _peakIndices(hihat, _FLOOR_SHARE[MIDI_HIHAT] * scale,
                              minGapFrames)
    for position, index in enumerate(hihatPeaks):
        # The snare has some high frequency content; the hi-hat must dominate.
        # A kick can also have a bright beater click, hence the kick ratio.
        if not (hihat[index] >= 0.3 * snare[index]
                and hihat[index] >= 0.10 * kick[index]
                and hihat[index] >= 0.10 * tom[index]):
            continue
        nextPeak = (hihatPeaks[position + 1]
                    if position + 1 < len(hihatPeaks) else None)
        note = _classifyCymbal(hihatEnergy, index, sampleRate, nextPeak)
        events.append((_timeAt(index, sampleRate), note))
    events.sort()
    _report(progress, "done", 100)
    return events


def estimateTempo(filename, minBpm=60, maxBpm=200, isolatePercussion=False,
                  progress=None):
    '''Estimate the tempo (beats per minute) of a recording.

    The onset strength envelope (sum of the band fluxes) is autocorrelated
    and the strongest periodicity between *minBpm* and *maxBpm* is returned.
    Note that the octave of a tempo is ambiguous (74 or 148 bpm): the value
    is a starting point that the user can correct in the dialog.
    '''
    unusedMagnitudes, fluxes, unusedEnergy, sampleRate = _analyse(
        filename, isolatePercussion=isolatePercussion, progress=progress)
    envelope = np.zeros(fluxes[0].shape[0], dtype=np.float32)
    for flux in fluxes:
        envelope += flux
    if envelope.size < 8 or envelope.max() <= 0.0:
        raise AudioImportError("No rhythm was detected in this file.")
    envelope = envelope - envelope.mean()
    autoCorrelation = np.correlate(envelope, envelope, mode="full")
    autoCorrelation = autoCorrelation[autoCorrelation.size // 2:]
    frameRate = sampleRate / float(HOP_SIZE)
    minLag = max(1, int(round(60.0 * frameRate / maxBpm)))
    maxLag = min(autoCorrelation.size - 1,
                 int(round(60.0 * frameRate / minBpm)))
    if maxLag <= minLag:
        raise AudioImportError("The audio file is too short to find a tempo.")
    lags = np.arange(minLag, maxLag + 1)
    bpms = 60.0 * frameRate / lags.astype(np.float64)
    # Prior centred on 120 bpm: a beat is usually closer to 120 than to 60,
    # which resolves the octave ambiguity of the autocorrelation.
    prior = np.exp(-0.5 * (np.log2(bpms / 120.0) / 0.6) ** 2)
    scores = autoCorrelation[minLag:maxLag + 1] * prior
    lag = int(lags[int(np.argmax(scores))])
    bpm = 60.0 * frameRate / float(lag)
    _report(progress, "done", 100)
    return int(round(bpm))


def transcribeToScore(filename, bpm=120, kitName=None, quantisation="1/16",
                      sensitivity=1.0, beatsPerMeasure=4, title=None,
                      isolatePercussion=False, progress=None):
    '''Transcribe an audio file and build a Score from it.

    See MidiImport.buildScoreFromEvents for the meaning of the arguments.
    Returns a tuple (score, unmappedMidiNotes).
    '''
    bpm = int(bpm)
    if bpm <= 0:
        raise AudioImportError("The tempo must be greater than zero.")
    events = transcribe(filename, sensitivity=sensitivity,
                        isolatePercussion=isolatePercussion,
                        progress=progress)
    if not events:
        raise AudioImportError("No drum hits were detected in this file.")
    noteEvents = [(seconds * bpm / 60.0, midiNote)
                  for seconds, midiNote in events]
    if title is None:
        base = os.path.basename(filename)
        title = os.path.splitext(base)[0]
    return MidiImport.buildScoreFromEvents(
        noteEvents,
        kitName=kitName,
        quantisation=quantisation,
        bpm=bpm,
        beatsPerMeasure=beatsPerMeasure,
        title=title)
