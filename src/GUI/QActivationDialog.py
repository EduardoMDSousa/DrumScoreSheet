# Copyright 2026 Ed3DTech
#
# This file is part of DrumScoreSheet.
#
# DrumScoreSheet is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
'''Dialog that asks for the activation code of this computer.'''
from PyQt5.QtWidgets import (QDialog, QDialogButtonBox, QLabel, QLineEdit,
                             QMessageBox, QPushButton, QVBoxLayout,
                             QApplication)

import DBActivation


class QActivationDialog(QDialog):
    def __init__(self, parent=None):
        super(QActivationDialog, self).__init__(parent)
        self.setWindowTitle(self.tr("DrumScoreSheet activation"))
        self.setMinimumWidth(460)

        layout = QVBoxLayout(self)
        info = QLabel(self.tr(
            "DrumScoreSheet needs an activation code for this computer.\n\n"
            "1. Copy the computer code below and send it to the author.\n"
            "2. Type the activation code you receive back and press OK."),
            self)
        info.setWordWrap(True)
        layout.addWidget(info)

        layout.addWidget(QLabel(self.tr("Computer code:"), self))
        self.machineEdit = QLineEdit(DBActivation.machineId(), self)
        self.machineEdit.setReadOnly(True)
        layout.addWidget(self.machineEdit)

        self.copyButton = QPushButton(self.tr("Copy computer code"), self)
        self.copyButton.clicked.connect(self._copyComputerCode)
        layout.addWidget(self.copyButton)

        layout.addWidget(QLabel(self.tr("Activation code:"), self))
        self.codeEdit = QLineEdit(self)
        self.codeEdit.setPlaceholderText("XXXX-XXXX")
        layout.addWidget(self.codeEdit)

        self.buttonBox = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel, self)
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)
        layout.addWidget(self.buttonBox)

        self.codeEdit.setFocus()

    def _copyComputerCode(self):
        QApplication.clipboard().setText(self.machineEdit.text())

    def accept(self):
        code = self.codeEdit.text()
        if not DBActivation.isValidCode(code):
            QMessageBox.warning(
                self, self.tr("Activation"),
                self.tr("The activation code is not valid for this computer."))
            self.codeEdit.setFocus()
            self.codeEdit.selectAll()
            return
        DBActivation.storeActivation(code)
        super(QActivationDialog, self).accept()
