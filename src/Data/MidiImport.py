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
'''Import a Standard MIDI File (.mid) as a DrumScoreSheet score.

The MIDI note numbers are mapped onto the drums of the chosen drum kit using
the MIDI note configured for each note head (Drum Kit Editor). By default only
the percussion channel (MIDI channel 10) is imported, which is where drum
tracks are normally written.
'''

import os

import mido

from Data import DrumKitFactory
from Data.Counter import CounterRegistry
from Data.MeasureCount import makeSimpleCount
from Data.NotePosition import NotePosition
from Data.ScoreFactory import ScoreFactory

#: MIDI channel of the percussion part (0-based: channel 10 is index 9).
PERCUSSION_CHANNEL = 9

#: Quantisation choices: label -> name of the DrumScoreSheet counter.
QUANTISATION_COUNTERS = [
    ("1/4", "Quarter Notes"),
    ("1/8", "8ths"),
    ("1/16", "16ths"),
    ("1/32", "32nds"),
]


class MidiImportError(Exception):
    '''Raised when a MIDI file cannot be read or contains no notes.'''


def availableKits():
    '''Return the names of the drum kits that can be used for the import.'''
    return list(DrumKitFactory.NAMED_DEFAULTS.keys())


def _measureLengthInQuarters(timeSignature):
    '''Length of a measure in quarter notes for a MIDI time signature.'''
    numerator = timeSignature.numerator
    denominator = timeSignature.denominator
    if not numerator or not denominator:
        return 4
    quarters = numerator * 4.0 / denominator
    if quarters <= 0:
        return 4
    return max(1, int(round(quarters)))


def readMidiNotes(filename, channel=PERCUSSION_CHANNEL):
    '''Read the note events of a MIDI file.

    Returns a dictionary with:
        notes: list of (start_tick, midi_note, velocity) sorted by start,
        ticksPerBeat: MIDI ticks per quarter note,
        bpm: tempo of the first tempo event (120 if there is none),
        beatsPerMeasure: length of a measure in quarter notes (4 if the
            file has no time signature).
    '''
    try:
        midiFile = mido.MidiFile(filename)
    except Exception as exc:
        raise MidiImportError(str(exc))

    ticksPerBeat = midiFile.ticks_per_beat
    bpm = 120
    beatsPerMeasure = 4
    foundTempo = False
    foundTimeSignature = False
    notes = []
    sounding = {}
    currentTick = 0
    try:
        messages = mido.merge_tracks(midiFile.tracks)
    except Exception as exc:
        raise MidiImportError(str(exc))
    for message in messages:
        currentTick += message.time
        if message.type == 'set_tempo' and not foundTempo:
            foundTempo = True
            bpm = int(round(mido.tempo2bpm(message.tempo)))
        elif message.type == 'time_signature' and not foundTimeSignature:
            foundTimeSignature = True
            beatsPerMeasure = _measureLengthInQuarters(message)
        elif channel is not None and getattr(message, 'channel', None) != channel:
            continue
        elif message.type == 'note_on' and message.velocity > 0:
            sounding.setdefault((message.channel, message.note), []).append(
                (currentTick, message.velocity))
        elif message.type in ('note_off', 'note_on'):
            key = (message.channel, message.note)
            if sounding.get(key):
                startTick, velocity = sounding[key].pop(0)
                notes.append((startTick, message.note, velocity))
    # Notes without a matching note_off: keep their start
    for (unusedChannel, note), starts in sounding.items():
        for startTick, velocity in starts:
            notes.append((startTick, note, velocity))
    notes.sort()
    if not notes and channel is not None:
        # Nothing on the percussion channel: import every channel instead.
        return readMidiNotes(filename, channel=None)
    return {'notes': notes,
            'ticksPerBeat': ticksPerBeat,
            'bpm': bpm,
            'beatsPerMeasure': beatsPerMeasure}


def buildNoteMap(kit):
    '''Map MIDI note numbers to (drumIndex, noteHead) for a drum kit.

    The default note head of each drum wins over the other note heads, so a
    plain MIDI note always lands on the normal head for that drum.
    '''
    mapping = {}
    for drumIndex, drum in enumerate(kit):
        note = drum.headData(drum.head).midiNote
        mapping.setdefault(note, (drumIndex, drum.head))
    for drumIndex, drum in enumerate(kit):
        for head in drum:
            note = drum.headData(head).midiNote
            mapping.setdefault(note, (drumIndex, head))
    return mapping


def buildScoreFromEvents(events, kitName=None, quantisation="1/16",
                         bpm=120, beatsPerMeasure=4, title=None):
    '''Create a Score from note events.

    events: iterable of (positionInQuarterNotes, midiNoteNumber).
    kitName: name of a default drum kit (None for the "Default" kit).
    quantisation: one of the labels in QUANTISATION_COUNTERS ("1/4", "1/8",
        "1/16", "1/32").
    bpm: tempo stored in the score.
    beatsPerMeasure: number of quarter notes in each measure.
    title: title of the new score.

    Returns a tuple (score, unmappedMidiNotes).
    '''
    counterName = dict(QUANTISATION_COUNTERS).get(quantisation)
    if counterName is None:
        raise MidiImportError("Unknown quantisation: %s" % quantisation)
    registry = CounterRegistry()
    counter = registry.getCounterByName(counterName)
    ticksPerCounterBeat = len(counter)

    kit = DrumKitFactory.DrumKitFactory.getNamedDefaultKit(kitName)
    noteMap = buildNoteMap(kit)

    beatsPerMeasure = max(1, int(beatsPerMeasure))
    ticksPerMeasure = ticksPerCounterBeat * beatsPerMeasure

    placed = set()
    lastTick = 0
    unmapped = set()
    for quarter, midiNote in events:
        target = noteMap.get(midiNote)
        if target is None:
            unmapped.add(midiNote)
            continue
        tick = int(round(quarter * ticksPerCounterBeat))
        if tick < 0:
            continue
        placed.add((tick, target))
        lastTick = max(lastTick, tick)

    if not placed:
        raise MidiImportError(
            "None of the notes match the notes of the '%s' drum kit."
            % (kitName or "Default"))

    numMeasures = max(1, lastTick // ticksPerMeasure + 1)
    measureCount = makeSimpleCount(counter, beatsPerMeasure)
    score = ScoreFactory.makeEmptyScore(numMeasures=numMeasures,
                                        counter=measureCount,
                                        kit=kit)
    for (tick, (drumIndex, head)) in placed:
        measureIndex, noteTime = divmod(tick, ticksPerMeasure)
        measure = score.getMeasureByIndex(measureIndex)
        measure.addNote(NotePosition(None, None, noteTime, drumIndex), head)

    scoreData = score.scoreData
    scoreData.title = title or "Untitled"
    scoreData.bpm = int(bpm)
    return score, unmapped


def buildScore(filename, kitName=None, quantisation="1/16",
               channel=PERCUSSION_CHANNEL, bpm=None, title=None):
    '''Create a Score from a MIDI file.

    kitName: name of a default drum kit (None for the "Default" kit).
    quantisation: one of the labels in QUANTISATION_COUNTERS ("1/4", "1/8",
        "1/16", "1/32").
    channel: MIDI channel to import (default: percussion, channel 10). Pass
        None to import all channels.
    bpm: tempo to store in the score (None uses the tempo of the MIDI file).

    Returns a tuple (score, unmappedMidiNotes).
    '''
    data = readMidiNotes(filename, channel=channel)
    if not data['notes']:
        raise MidiImportError("The MIDI file contains no notes.")
    ticksPerQuarter = float(data['ticksPerBeat'])
    events = [(startTick / ticksPerQuarter, midiNote)
              for startTick, midiNote, unusedVelocity in data['notes']]
    if title is None:
        base = os.path.basename(filename)
        title = os.path.splitext(base)[0]
    return buildScoreFromEvents(events,
                                kitName=kitName,
                                quantisation=quantisation,
                                bpm=int(bpm or data['bpm']),
                                beatsPerMeasure=data['beatsPerMeasure'],
                                title=title)
