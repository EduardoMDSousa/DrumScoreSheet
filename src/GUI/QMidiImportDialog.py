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
'''Options dialog for File -> Import MIDI.'''

import os

from PyQt5.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox,
                             QFormLayout, QLabel, QSpinBox, QVBoxLayout)

from Data import DefaultKits, MidiImport


class QMidiImportDialog(QDialog):
    def __init__(self, parent=None, filename=None, defaultKit=None,
                 defaultQuantisation="1/16", defaultPercussionOnly=True):
        super(QMidiImportDialog, self).__init__(parent)
        self.setWindowTitle(self.tr("Import MIDI file"))
        if defaultKit is None:
            defaultKit = DefaultKits.preferredKitName()
        layout = QVBoxLayout(self)

        name = os.path.basename(filename) if filename else ""
        fileLabel = QLabel(self.tr("File: %s") % name, self)
        fileLabel.setWordWrap(True)
        layout.addWidget(fileLabel)

        form = QFormLayout()
        self.kitCombo = QComboBox(self)
        for kitName in MidiImport.availableKits():
            self.kitCombo.addItem(kitName)
        if defaultKit:
            index = self.kitCombo.findText(defaultKit)
            if index >= 0:
                self.kitCombo.setCurrentIndex(index)
        form.addRow(self.tr("Drum kit"), self.kitCombo)

        self.quantisationCombo = QComboBox(self)
        for label, unusedCounter in MidiImport.QUANTISATION_COUNTERS:
            self.quantisationCombo.addItem(label)
        index = self.quantisationCombo.findText(defaultQuantisation)
        if index >= 0:
            self.quantisationCombo.setCurrentIndex(index)
        form.addRow(self.tr("Quantisation"), self.quantisationCombo)

        self.percussionCheck = QCheckBox(
            self.tr("Only the percussion channel (channel 10)"), self)
        self.percussionCheck.setChecked(defaultPercussionOnly)
        form.addRow(self.percussionCheck)

        self.bpmSpin = QSpinBox(self)
        self.bpmSpin.setRange(0, 400)
        self.bpmSpin.setSpecialValueText(self.tr("From MIDI file"))
        self.bpmSpin.setValue(0)
        form.addRow(self.tr("Tempo (BPM)"), self.bpmSpin)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def getValues(self):
        '''Return (kitName, quantisation, percussionOnly, bpm).'''
        kitName = str(self.kitCombo.currentText())
        quantisation = str(self.quantisationCombo.currentText())
        percussionOnly = self.percussionCheck.isChecked()
        bpm = self.bpmSpin.value() or None
        return (kitName, quantisation, percussionOnly, bpm)
