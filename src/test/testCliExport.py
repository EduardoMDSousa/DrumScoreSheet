import os
import shutil
import tempfile
import unittest
import wave

import numpy as np

import DrumScoreSheet
from Data.NotePosition import NotePosition
from Data.ScoreFactory import ScoreFactory
from Data.ScoreSerializer import ScoreSerializer

RATE = 44100


def _writeKickHatPattern(path):
    '''A one-bar WAV with a kick on every beat and hi-hats on the offbeats.'''
    beat = 0.5
    signal = np.zeros(int(RATE * (beat * 4 + 0.4)), dtype=np.float32)
    length = int(0.18 * RATE)
    t = np.arange(length) / RATE
    kick = (0.9 * np.sin(2 * np.pi * 55 * t)
            * np.exp(-t / 0.05)).astype(np.float32)
    lengthH = int(0.05 * RATE)
    th = np.arange(lengthH) / RATE
    noise = np.random.default_rng(3).standard_normal(lengthH).astype(np.float32)
    spectrum = np.fft.rfft(noise)
    freqs = np.fft.rfftfreq(lengthH, 1.0 / RATE)
    spectrum[(freqs < 6000) | (freqs > 11000)] = 0
    hihat = (np.fft.irfft(spectrum, n=lengthH)
             * 0.3 * np.exp(-th / 0.012)).astype(np.float32)
    for index in range(4):
        start = int(index * beat * RATE)
        signal[start:start + length] += kick
        signal[start:start + lengthH] += hihat
        half = int((index * beat + beat / 2) * RATE)
        signal[half:half + lengthH] += hihat
    signal *= 0.9 / float(np.abs(signal).max())
    with wave.open(path, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes((signal * 32767).astype("<i2").tobytes())


class TestCliExport(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.mkdtemp(prefix="dssCliExport")
        self.scorePath = os.path.join(self.tempdir, "song.brp")
        score = ScoreFactory.makeEmptyScore(2)
        measure = score.getMeasureByIndex(0)
        measure.addNote(NotePosition(None, None, 0, 1), 'o')
        ScoreSerializer.saveScore(score, self.scorePath)

    def tearDown(self):
        shutil.rmtree(self.tempdir, ignore_errors=True)

    def testExportTxt(self):
        code = DrumScoreSheet._exportScore(self.scorePath, "txt")
        self.assertEqual(0, code)
        outPath = os.path.join(self.tempdir, "song.txt")
        self.assertTrue(os.path.exists(outPath))
        with open(outPath, encoding="utf-8") as handle:
            self.assertIn("Title", handle.read())

    def testExportMidi(self):
        code = DrumScoreSheet._exportScore(self.scorePath, "mid")
        self.assertEqual(0, code)
        outPath = os.path.join(self.tempdir, "song.mid")
        self.assertTrue(os.path.exists(outPath))
        with open(outPath, "rb") as handle:
            self.assertEqual(b"MThd", handle.read(4))

    def testExportToOutputBaseName(self):
        target = os.path.join(self.tempdir, "other")
        code = DrumScoreSheet._exportScore(self.scorePath, "txt", target)
        self.assertEqual(0, code)
        self.assertTrue(os.path.exists(target + ".txt"))

    def testExportToOutputFolder(self):
        folder = os.path.join(self.tempdir, "out")
        os.makedirs(folder)
        code = DrumScoreSheet._exportScore(self.scorePath, "txt", folder)
        self.assertEqual(0, code)
        self.assertTrue(os.path.exists(os.path.join(folder, "song.txt")))

    def testUnknownFormatFails(self):
        self.assertEqual(1, DrumScoreSheet._exportScore(self.scorePath, "xyz"))

    def testMissingScoreFileFails(self):
        missing = os.path.join(self.tempdir, "missing.brp")
        self.assertEqual(1, DrumScoreSheet._exportScore(missing, "txt"))

    def testTranscribeAudioCreatesScore(self):
        wav = os.path.join(self.tempdir, "pattern.wav")
        _writeKickHatPattern(wav)
        target = os.path.join(self.tempdir, "transcribed")
        code = DrumScoreSheet._transcribeAudio(wav, bpm=120, output=target)
        self.assertEqual(0, code)
        self.assertTrue(os.path.exists(target + ".brp"))
        score = ScoreSerializer.loadScore(target + ".brp")
        self.assertEqual(120, score.scoreData.bpm)
        self.assertGreaterEqual(score.numMeasures(), 1)

    def testTranscribeMissingAudioFails(self):
        missing = os.path.join(self.tempdir, "missing.wav")
        self.assertEqual(1, DrumScoreSheet._transcribeAudio(missing, bpm=120))


if __name__ == "__main__":
    unittest.main()
