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
'''Options dialog and worker thread for File -> Import Audio.'''

import os

from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog,
                             QDialogButtonBox, QFormLayout, QHBoxLayout,
                             QLabel, QMessageBox, QPushButton, QSpinBox,
                             QVBoxLayout)

from Data import AudioImport, DefaultKits, MidiImport


class AudioTranscriptionThread(QThread):
    '''Runs AudioImport.transcribeToScore() without blocking the GUI.'''

    progressChanged = pyqtSignal(str, int)
    finishedTranscription = pyqtSignal(bool, object, object)

    def __init__(self, filename, options, parent=None):
        super(AudioTranscriptionThread, self).__init__(parent)
        self._filename = filename
        self._options = options
        self._cancelled = False

    def cancel(self):
        self._cancelled = True

    def _onProgress(self, stage, percent):
        if self._cancelled:
            return False
        self.progressChanged.emit(stage, percent)
        return True

    def run(self):
        try:
            result = AudioImport.transcribeToScore(
                self._filename,
                progress=self._onProgress,
                **self._options)
            if self._cancelled:
                self.finishedTranscription.emit(False, None, "cancelled")
            else:
                self.finishedTranscription.emit(True, result, None)
        except AudioImport.TranscriptionCancelled:
            self.finishedTranscription.emit(False, None, "cancelled")
        except AudioImport.AudioImportError as exc:
            self.finishedTranscription.emit(False, None, str(exc))
        except Exception as exc:  # unexpected problem: report, never crash
            self.finishedTranscription.emit(False, None, str(exc))


class QAudioImportDialog(QDialog):
    def __init__(self, parent=None, filename=None, defaultKit=None,
                 defaultQuantisation="1/16", defaultBpm=120,
                 defaultSensitivity=5, defaultBeatsPerMeasure=4):
        super(QAudioImportDialog, self).__init__(parent)
        self.setWindowTitle(self.tr("Import audio file"))
        if defaultKit is None:
            defaultKit = DefaultKits.preferredKitName()
        self._filename = filename
        layout = QVBoxLayout(self)

        name = os.path.basename(filename) if filename else ""
        fileLabel = QLabel(self.tr("File: %s") % name, self)
        fileLabel.setWordWrap(True)
        layout.addWidget(fileLabel)

        hint = QLabel(self.tr("Works best on a drum-only recording or on a "
                              "drum stem separated from the mix."), self)
        hint.setWordWrap(True)
        layout.addWidget(hint)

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

        bpmRow = QHBoxLayout()
        self.bpmSpin = QSpinBox(self)
        self.bpmSpin.setRange(20, 300)
        self.bpmSpin.setValue(defaultBpm)
        bpmRow.addWidget(self.bpmSpin)
        self.detectBpmButton = QPushButton(
            self.tr("Detect from audio"), self)
        self.detectBpmButton.setToolTip(
            self.tr("Estimate the tempo from the recording"))
        self.detectBpmButton.clicked.connect(self._detectBpm)
        bpmRow.addWidget(self.detectBpmButton)
        form.addRow(self.tr("Tempo (BPM)"), bpmRow)

        self.beatsSpin = QSpinBox(self)
        self.beatsSpin.setRange(1, 12)
        self.beatsSpin.setValue(defaultBeatsPerMeasure)
        form.addRow(self.tr("Beats per measure"), self.beatsSpin)

        self.sensitivitySpin = QSpinBox(self)
        self.sensitivitySpin.setRange(1, 10)
        self.sensitivitySpin.setValue(defaultSensitivity)
        form.addRow(self.tr("Detection sensitivity"), self.sensitivitySpin)

        self.percussionCheck = QCheckBox(
            self.tr("Isolate percussion (fewer false hits on a full mix)"),
            self)
        form.addRow("", self.percussionCheck)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _detectBpm(self):
        if not self._filename:
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            bpm = AudioImport.estimateTempo(self._filename)
        except AudioImport.AudioImportError as exc:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, self.tr("Could not detect the tempo"),
                                str(exc))
            return
        QApplication.restoreOverrideCursor()
        self.bpmSpin.setValue(bpm)

    def getValues(self):
        '''Return (kitName, quantisation, bpm, beatsPerMeasure, sensitivity,
        isolatePercussion).'''
        kitName = str(self.kitCombo.currentText())
        quantisation = str(self.quantisationCombo.currentText())
        bpm = self.bpmSpin.value()
        beatsPerMeasure = self.beatsSpin.value()
        sensitivity = self.sensitivitySpin.value() / 5.0
        isolate = self.percussionCheck.isChecked()
        return (kitName, quantisation, bpm, beatsPerMeasure, sensitivity,
                isolate)
