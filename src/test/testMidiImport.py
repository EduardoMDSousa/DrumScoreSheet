import os
import shutil
import tempfile
import unittest

import mido

from Data import MidiImport


def _writeMidi(path, events, bpm=120, numerator=4, denominator=4, channel=9,
               ticksPerBeat=480):
    '''Write a type 1 MIDI file. events: list of (tick, noteNumber).'''
    midiFile = mido.MidiFile(type=1, ticks_per_beat=ticksPerBeat)
    track = mido.MidiTrack()
    midiFile.tracks.append(track)
    track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm),
                                  time=0))
    track.append(mido.MetaMessage('time_signature', numerator=numerator,
                                  denominator=denominator, time=0))
    lastTick = 0
    for tick, note in sorted(events):
        track.append(mido.Message('note_on', channel=channel, note=note,
                                  velocity=100, time=tick - lastTick))
        track.append(mido.Message('note_off', channel=channel, note=note,
                                  velocity=0, time=0))
        lastTick = tick
    midiFile.save(path)


class TestMidiImport(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.mkdtemp(prefix="dssMidiImport")
        self.path = os.path.join(self.tempdir, "pattern.mid")

    def tearDown(self):
        shutil.rmtree(self.tempdir, ignore_errors=True)

    def testReadsNotesTempoAndTimeSignature(self):
        _writeMidi(self.path, [(0, 36), (480, 38)], bpm=90,
                   numerator=3, denominator=4)
        data = MidiImport.readMidiNotes(self.path)
        self.assertEqual(2, len(data['notes']))
        self.assertEqual(90, data['bpm'])
        self.assertEqual(3, data['beatsPerMeasure'])

    def testBuildScoreMapsNotesToKit(self):
        # hi-hat 8ths + kick on 1 and 3 + snare on 2 and 4 (4/4, 480 ticks/beat)
        events = []
        for eighth in range(8):
            events.append((eighth * 240, 42))
        events += [(0, 36), (960, 36), (480, 38), (1440, 38)]
        _writeMidi(self.path, events)
        score, unmapped = MidiImport.buildScore(self.path)
        self.assertEqual(set(), unmapped)
        self.assertEqual(1, score.numMeasures())
        self.assertEqual("pattern", score.scoreData.title)
        measure = score.getMeasureByIndex(0)
        notes = sorted((pos.noteTime, pos.drumIndex, head)
                       for pos, head in measure)
        expected = [(0, 1, 'o'), (0, 7, 'x'), (2, 7, 'x'),
                    (4, 3, 'o'), (4, 7, 'x'), (6, 7, 'x'),
                    (8, 1, 'o'), (8, 7, 'x'), (10, 7, 'x'),
                    (12, 3, 'o'), (12, 7, 'x'), (14, 7, 'x')]
        self.assertEqual(expected, notes)

    def testQuantisationSnapsToGrid(self):
        # One note one 16th after the start: with 1/4 quantisation it lands
        # on the beat, with 1/16 it keeps its position.
        _writeMidi(self.path, [(0, 36), (120, 36)])
        coarse, unused = MidiImport.buildScore(self.path, quantisation="1/4")
        measure = coarse.getMeasureByIndex(0)
        times = sorted(pos.noteTime for pos, head in measure)
        self.assertEqual([0], times)
        fine, unused = MidiImport.buildScore(self.path, quantisation="1/16")
        measure = fine.getMeasureByIndex(0)
        times = sorted(pos.noteTime for pos, head in measure)
        self.assertEqual([0, 1], times)

    def testSplitsIntoMeasures(self):
        # Two bars of quarter notes
        _writeMidi(self.path, [(i * 480, 36) for i in range(8)])
        score, unused = MidiImport.buildScore(self.path, quantisation="1/4")
        self.assertEqual(2, score.numMeasures())

    def testUnmappedNotesAreReported(self):
        _writeMidi(self.path, [(0, 36), (0, 99)])
        unused, unmapped = MidiImport.buildScore(self.path)
        self.assertEqual({99}, unmapped)

    def testEmptyFileRaises(self):
        _writeMidi(self.path, [])
        with self.assertRaises(MidiImport.MidiImportError):
            MidiImport.buildScore(self.path)

    def testNoMatchingNotesRaises(self):
        _writeMidi(self.path, [(0, 99)])
        with self.assertRaises(MidiImport.MidiImportError):
            MidiImport.buildScore(self.path)

    def testOtherChannelsAreImportedWhenPercussionIsEmpty(self):
        _writeMidi(self.path, [(0, 36)], channel=0)
        data = MidiImport.readMidiNotes(self.path)
        self.assertEqual(1, len(data['notes']))


if __name__ == "__main__":
    unittest.main()
