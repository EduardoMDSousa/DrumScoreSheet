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
'''Recovery autosave and rolling backup of score files.

The autosave copy lives in the application data folder and is written while
the score has unsaved changes. If DrumScoreSheet is closed unexpectedly the
copy is offered for recovery on the next start. The copy is removed as soon as
the score is saved or the application is closed normally.

Before an existing ``.brp`` file is overwritten, a copy of the previous
version is kept next to it as ``<file>.bak``.
'''

import json
import os
import shutil
import time

from PyQt5.QtCore import QStandardPaths

from Data.ScoreSerializer import ScoreSerializer

#: How often the score is autosaved while it has unsaved changes (ms).
AUTOSAVE_INTERVAL_MS = 60000

#: Suffix of the copy kept next to an existing score file.
BACKUP_SUFFIX = ".bak"

_AUTOSAVE_NAME = "recovery.brp"
_META_NAME = "recovery.json"


def autosaveDirectory():
    '''Folder holding the recovery copy (created if needed).'''
    base = QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)
    if not base:
        base = os.path.join(os.path.expanduser("~"), ".drumscoresheet")
    folder = os.path.join(base, "autosave")
    if not os.path.isdir(folder):
        os.makedirs(folder, exist_ok=True)
    return folder


def autosavePaths():
    '''Return the (score, metadata) paths of the recovery copy.'''
    folder = autosaveDirectory()
    return (os.path.join(folder, _AUTOSAVE_NAME),
            os.path.join(folder, _META_NAME))


def writeAutosave(score, originalFilename=None):
    '''Write the recovery copy of a score and its metadata.'''
    scorePath, metaPath = autosavePaths()
    tempPath = scorePath + ".tmp"
    ScoreSerializer.saveScore(score, tempPath)
    os.replace(tempPath, scorePath)
    info = {"original": originalFilename or "", "saved": time.time()}
    with open(metaPath, "w", encoding="utf-8") as handle:
        json.dump(info, handle)
    return scorePath


def autosaveInfo():
    '''Return {'path', 'original', 'saved'} for a pending recovery copy.

    Returns None when there is nothing to recover.
    '''
    scorePath, metaPath = autosavePaths()
    if not os.path.exists(scorePath):
        return None
    original = ""
    saved = None
    try:
        with open(metaPath, encoding="utf-8") as handle:
            data = json.load(handle)
        original = data.get("original") or ""
        saved = data.get("saved")
    except (OSError, ValueError):
        pass
    return {"path": scorePath, "original": original, "saved": saved}


def clearAutosave():
    '''Remove the recovery copy and its metadata.'''
    scorePath, metaPath = autosavePaths()
    for path in (scorePath, metaPath, scorePath + ".tmp"):
        try:
            os.remove(path)
        except OSError:
            pass


def backupFile(filename):
    '''Copy *filename* to ``<filename>.bak`` before it is overwritten.

    Returns the backup path, or None when there was nothing to back up or the
    copy failed.
    '''
    if not filename or not os.path.exists(filename):
        return None
    backupPath = filename + BACKUP_SUFFIX
    try:
        shutil.copy2(filename, backupPath)
    except OSError:
        return None
    return backupPath
