import os
import shutil
import tempfile
import unittest
import wave

import numpy as np

from Data import AudioImport

RATE = 44100


def _bandNoise(length, low, high, rate=RATE, seed=1):
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(length).astype(np.float32)
    spectrum = np.fft.rfft(noise)
    frequencies = np.fft.rfftfreq(length, 1.0 / rate)
    spectrum[(frequencies < low) | (frequencies > high)] = 0
    return np.fft.irfft(spectrum, n=length).astype(np.float32)


def _writeDrumPattern(path, bpm=120, bars=2, rate=RATE):
    '''Write a WAV with kick on 1/3, snare on 2/4 and hi-hat on 8ths.'''
    beat = 60.0 / bpm
    duration = beat * 4 * bars
    signal = np.zeros(int(rate * duration) + rate // 2, dtype=np.float32)
    lengthK = int(0.18 * rate)
    tl = np.arange(lengthK) / rate
    kick = (0.9 * np.sin(2 * np.pi * 55 * tl)
            * np.exp(-tl / 0.05)).astype(np.float32)
    lengthS = int(0.14 * rate)
    ts = np.arange(lengthS) / rate
    snare = (_bandNoise(lengthS, 180, 2500)
             * 0.5 * np.exp(-ts / 0.03)).astype(np.float32)
    lengthH = int(0.05 * rate)
    th = np.arange(lengthH) / rate
    hihat = (_bandNoise(lengthH, 6000, 11000)
             * 0.35 * np.exp(-th / 0.012)).astype(np.float32)

    def add(at, samples):
        start = int(at * rate)
        end = min(len(signal), start + len(samples))
        signal[start:end] += samples[:end - start]

    for bar in range(bars):
        for beatIndex in range(4):
            at = (bar * 4 + beatIndex) * beat
            if beatIndex % 2 == 0:
                add(at, kick)
            else:
                add(at, snare)
            add(at, hihat)
            add(at + beat / 2, hihat)
    peak = float(np.abs(signal).max())
    if peak > 0:
        signal = signal / peak * 0.9
    with wave.open(path, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes((signal * 32767).astype("<i2").tobytes())
    return beat


def _writeFullKitPattern(path, bpm=120, rate=RATE):
    '''Crash on bar 1, tom on beat 3, kick/snare on 1,3/2,4, hi-hat on 8ths.'''
    beat = 60.0 / bpm
    signal = np.zeros(int(rate * (beat * 4 * 2 + 1.6)), dtype=np.float32)
    lengthK = int(0.18 * rate)
    tl = np.arange(lengthK) / rate
    kick = (0.9 * np.sin(2 * np.pi * 55 * tl)
            * np.exp(-tl / 0.05)).astype(np.float32)
    lengthT = int(0.30 * rate)
    tt = np.arange(lengthT) / rate
    tom = (0.7 * np.sin(2 * np.pi * 150 * tt)
           * np.exp(-tt / 0.09)).astype(np.float32)
    lengthS = int(0.14 * rate)
    ts = np.arange(lengthS) / rate
    snare = (_bandNoise(lengthS, 250, 2500)
             * 0.5 * np.exp(-ts / 0.03)).astype(np.float32)
    lengthH = int(0.05 * rate)
    th = np.arange(lengthH) / rate
    hihat = (_bandNoise(lengthH, 6000, 11000)
             * 0.35 * np.exp(-th / 0.012)).astype(np.float32)
    lengthC = int(1.5 * rate)
    tc = np.arange(lengthC) / rate
    crash = (_bandNoise(lengthC, 5000, 11000)
             * 0.4 * np.exp(-tc / 0.5)).astype(np.float32)

    def add(at, samples):
        start = int(at * rate)
        end = min(len(signal), start + len(samples))
        signal[start:end] += samples[:end - start]

    for bar in range(2):
        base = bar * 4 * beat
        if bar == 0:
            add(base, crash)
        add(base, kick)
        add(base, hihat)
        add(base + beat, snare)
        add(base + beat, hihat)
        add(base + 2 * beat, tom)
        add(base + 2 * beat, hihat)
        add(base + 3 * beat, snare)
        add(base + 3 * beat, hihat)
        for half in range(4):
            add(base + (half + 0.5) * beat, hihat)
    signal *= 0.9 / float(np.abs(signal).max())
    with wave.open(path, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes((signal * 32767).astype("<i2").tobytes())


def _writeToneHits(path, hits, rate=RATE):
    '''Write one short tone hit per (time_seconds, frequency) pair.'''
    end = max(t for t, _f in hits) + 1.0
    signal = np.zeros(int(rate * end), dtype=np.float32)
    for when, frequency in hits:
        length = int(0.30 * rate)
        t = np.arange(length) / rate
        tone = (0.8 * np.sin(2 * np.pi * frequency * t)
                * np.exp(-t / 0.09)).astype(np.float32)
        start = int(when * rate)
        signal[start:start + length] += tone
    with wave.open(path, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes((signal * 32767).astype("<i2").tobytes())


def _writeNoiseHit(path, decay, rate=RATE):
    '''Write a single high frequency burst with the given decay constant.'''
    length = int(2.0 * rate)
    t = np.arange(length) / rate
    noise = _bandNoise(length, 5000, 11000) * (0.5 * np.exp(-t / decay))
    signal = noise.astype(np.float32)
    signal *= 0.9 / float(np.abs(signal).max())
    with wave.open(path, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes((signal * 32767).astype("<i2").tobytes())


class TestAudioImport(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.mkdtemp(prefix="dssAudioImport")
        self.path = os.path.join(self.tempdir, "pattern.wav")
        self.beat = _writeDrumPattern(self.path)

    def tearDown(self):
        shutil.rmtree(self.tempdir, ignore_errors=True)

    def testDecodeWav(self):
        signal, rate = AudioImport.decodeAudio(self.path)
        self.assertEqual(AudioImport.ANALYSIS_SR, rate)
        self.assertGreater(len(signal), rate * 4)
        self.assertLessEqual(float(np.abs(signal).max()), 1.0)

    def testTranscribeDetectsAllHits(self):
        events = AudioImport.transcribe(self.path)
        kicks = [t for t, note in events if note == AudioImport.MIDI_KICK]
        snares = [t for t, note in events if note == AudioImport.MIDI_SNARE]
        hats = [t for t, note in events if note == AudioImport.MIDI_HIHAT]
        self.assertEqual(4, len(kicks))
        self.assertEqual(4, len(snares))
        self.assertEqual(16, len(hats))
        for index, seconds in enumerate(kicks):
            self.assertAlmostEqual(index * 2 * self.beat, seconds, delta=0.05)
        for index, seconds in enumerate(snares):
            self.assertAlmostEqual(index * 2 * self.beat + self.beat,
                                   seconds, delta=0.05)

    def testTranscribeToScoreBuildsMeasures(self):
        score, unmapped = AudioImport.transcribeToScore(
            self.path, bpm=120, quantisation="1/16")
        self.assertEqual(set(), unmapped)
        self.assertEqual(120, score.scoreData.bpm)
        self.assertEqual("pattern", score.scoreData.title)
        # 2 bars of 4/4
        self.assertEqual(2, score.numMeasures())
        firstMeasure = score.getMeasureByIndex(0)
        notes = sorted((pos.noteTime, pos.drumIndex)
                       for pos, head in firstMeasure)
        # kick (drum 1) on beats 0 and 8, snare (drum 3) on 4 and 12,
        # hi-hat (drum 7) on every 16th pair start (0,2,4,...14)
        self.assertIn((0, 1), notes)
        self.assertIn((8, 1), notes)
        self.assertIn((4, 3), notes)
        self.assertIn((12, 3), notes)
        self.assertEqual(8, len([n for n in notes if n[1] == 7]))

    def testBeatsPerMeasureIsHonoured(self):
        score, unused = AudioImport.transcribeToScore(
            self.path, bpm=120, quantisation="1/16", beatsPerMeasure=2)
        self.assertEqual(4, score.numMeasures())

    def testHigherSensitivityFindsAtLeastAsManyHits(self):
        quiet = AudioImport.transcribe(self.path, sensitivity=0.4)
        loud = AudioImport.transcribe(self.path, sensitivity=2.0)
        self.assertGreaterEqual(len(loud), len(quiet))

    def testUnsupportedExtensionRaises(self):
        other = os.path.join(self.tempdir, "pattern.txt")
        open(other, "w").close()
        with self.assertRaises(AudioImport.AudioImportError):
            AudioImport.transcribe(other)

    def testMissingFileRaises(self):
        with self.assertRaises(AudioImport.AudioImportError):
            AudioImport.transcribe(os.path.join(self.tempdir, "missing.wav"))

    def testEmptyWavRaises(self):
        empty = os.path.join(self.tempdir, "empty.wav")
        with wave.open(empty, "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(RATE)
            handle.writeframes(b"")
        with self.assertRaises(AudioImport.AudioImportError):
            AudioImport.transcribe(empty)

    def testZeroTempoRaises(self):
        with self.assertRaises(AudioImport.AudioImportError):
            AudioImport.transcribeToScore(self.path, bpm=0)

    def testDetectsTomAndCrash(self):
        full = os.path.join(self.tempdir, "full.wav")
        _writeFullKitPattern(full)
        events = AudioImport.transcribe(full)
        counts = {}
        for unused_time, note in events:
            counts[note] = counts.get(note, 0) + 1
        self.assertEqual(2, counts.get(AudioImport.MIDI_KICK, 0))
        self.assertEqual(4, counts.get(AudioImport.MIDI_SNARE, 0))
        self.assertEqual(2, counts.get(AudioImport.MIDI_TOM, 0))
        self.assertEqual(1, counts.get(AudioImport.MIDI_CRASH, 0))

    def testEstimateTempo(self):
        self.assertEqual(120, AudioImport.estimateTempo(self.path))

    def testPercussionIsolationKeepsDetections(self):
        plain = AudioImport.transcribe(self.path)
        isolated = AudioImport.transcribe(self.path, isolatePercussion=True)
        self.assertEqual(len(plain), len(isolated))

    def testTomsAreSplitByPitch(self):
        path = os.path.join(self.tempdir, "toms.wav")
        _writeToneHits(path, [(0.0, 100.0), (1.0, 150.0), (2.0, 220.0)])
        events = AudioImport.transcribe(path)
        notes = sorted(note for unused_t, note in events)
        self.assertEqual([43, 47, 50], notes)

    def testSustainedCymbalBecomesRide(self):
        path = os.path.join(self.tempdir, "ride.wav")
        _writeNoiseHit(path, 0.30)
        events = AudioImport.transcribe(path)
        self.assertEqual(1, len(events))
        self.assertEqual(AudioImport.MIDI_RIDE, events[0][1])

    def testLongCymbalBecomesCrash(self):
        path = os.path.join(self.tempdir, "crash.wav")
        _writeNoiseHit(path, 1.00)
        events = AudioImport.transcribe(path)
        self.assertEqual(1, len(events))
        self.assertEqual(AudioImport.MIDI_CRASH, events[0][1])

    def testProgressIsReportedAndCanCancel(self):
        stages = []
        AudioImport.transcribe(
            self.path, progress=lambda stage, percent: stages.append(stage))
        self.assertIn("decode", stages)
        self.assertIn("done", stages)

        def cancelAtBands(stage, percent):
            return stage != "bands"

        with self.assertRaises(AudioImport.AudioImportError):
            AudioImport.transcribe(self.path, progress=cancelAtBands)


if __name__ == "__main__":
    unittest.main()
