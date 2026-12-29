import os
import shutil
import tempfile
import unittest
from unittest import mock

from Data.ScoreFactory import ScoreFactory
from GUI import DBAutosave


class _FakeStandardPaths(object):
    AppDataLocation = 7

    def __init__(self, folder):
        self.folder = folder

    def writableLocation(self, unusedKind):
        return self.folder


class TestAutosave(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.mkdtemp(prefix="dssAutosave")
        fake = _FakeStandardPaths(self.tempdir)
        self.patcher = mock.patch.object(DBAutosave, "QStandardPaths", fake)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        shutil.rmtree(self.tempdir, ignore_errors=True)

    def testNoAutosaveByDefault(self):
        self.assertIsNone(DBAutosave.autosaveInfo())

    def testWriteAndReadAutosave(self):
        score = ScoreFactory.makeEmptyScore(4)
        path = DBAutosave.writeAutosave(score, "C:/scores/song.brp")
        self.assertTrue(os.path.exists(path))
        info = DBAutosave.autosaveInfo()
        self.assertIsNotNone(info)
        self.assertEqual("C:/scores/song.brp", info["original"])
        self.assertIsNotNone(info["saved"])
        self.assertEqual(path, info["path"])

    def testWriteAutosaveWithoutOriginalName(self):
        score = ScoreFactory.makeEmptyScore(2)
        DBAutosave.writeAutosave(score)
        info = DBAutosave.autosaveInfo()
        self.assertEqual("", info["original"])

    def testClearAutosave(self):
        score = ScoreFactory.makeEmptyScore(2)
        DBAutosave.writeAutosave(score)
        DBAutosave.clearAutosave()
        self.assertIsNone(DBAutosave.autosaveInfo())

    def testClearAutosaveTwiceIsSafe(self):
        DBAutosave.clearAutosave()
        DBAutosave.clearAutosave()
        self.assertIsNone(DBAutosave.autosaveInfo())

    def testBackupFileCopiesPreviousVersion(self):
        path = os.path.join(self.tempdir, "score.brp")
        with open(path, "w") as handle:
            handle.write("previous version")
        backup = DBAutosave.backupFile(path)
        self.assertEqual(path + DBAutosave.BACKUP_SUFFIX, backup)
        with open(backup) as handle:
            self.assertEqual("previous version", handle.read())

    def testBackupMissingFileReturnsNone(self):
        self.assertIsNone(DBAutosave.backupFile(
            os.path.join(self.tempdir, "missing.brp")))
        self.assertIsNone(DBAutosave.backupFile(None))


if __name__ == "__main__":
    unittest.main()
