'''
Created on Apr 9, 2016

@author: mike_000
'''
import unittest
import io
import os
import shutil
import sys
import tempfile
from unittest import mock
from Notation import lilypond
from Data.DrumKitFactory import DrumKitFactory
from Data.Counter import CounterRegistry
from Data.Measure import Measure
from Data.MeasureCount import MeasureCount

_REG = CounterRegistry()


class TestBundledLilypond(unittest.TestCase):
    """The application can ship its own copy of LilyPond."""

    def setUp(self):
        self.baseDir = tempfile.mkdtemp(prefix="dssLilypondTest")

    def tearDown(self):
        shutil.rmtree(self.baseDir, ignore_errors=True)

    def _makeBundledLilypond(self, relativeParts):
        path = os.path.join(self.baseDir, *relativeParts)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as handle:
            handle.write("")
        return path

    def _frozenApp(self):
        return _frozenApp(self.baseDir)

    def testFrozenBuildFindsBundledLilypond(self):
        expected = self._makeBundledLilypond(
            ("lilypond", "bin", "lilypond.exe"))
        with self._frozenApp():
            self.assertEqual(lilypond._findBundledLilyPath(), expected)

    def testVersionedLilypondFolderIsFound(self):
        expected = self._makeBundledLilypond(
            ("lilypond-2.26.0", "bin", "lilypond.exe"))
        with self._frozenApp():
            self.assertEqual(lilypond._findBundledLilyPath(), expected)

    def testInstallerLayoutIsFound(self):
        expected = self._makeBundledLilypond(
            ("lilypond", "usr", "bin", "lilypond.exe"))
        with self._frozenApp():
            self.assertEqual(lilypond._findBundledLilyPath(), expected)

    def testLilypondFolderWinsOverVersionedFolder(self):
        expected = self._makeBundledLilypond(
            ("lilypond", "bin", "lilypond.exe"))
        self._makeBundledLilypond(
            ("lilypond-2.27.6", "bin", "lilypond.exe"))
        with self._frozenApp():
            self.assertEqual(lilypond._findBundledLilyPath(), expected)

    def testNoBundledLilypondReturnsNone(self):
        with self._frozenApp():
            self.assertIsNone(lilypond._findBundledLilyPath())

    def testSourceCheckoutUsesRepositoryRoot(self):
        repoRoot = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(
                lilypond.__file__))))
        self.assertIn(repoRoot, lilypond._bundledBaseDirs())


class _frozenApp(object):
    """Pretend to be a PyInstaller build located in ``baseDir``."""

    def __init__(self, baseDir, exeName="DrumScoreSheet.exe"):
        self.exePath = os.path.join(baseDir, exeName)
        self.meiPath = os.path.join(baseDir, "_internal")

    def __enter__(self):
        self._patches = [
            mock.patch.object(sys, "frozen", True, create=True),
            mock.patch.object(sys, "executable", self.exePath),
            mock.patch.object(sys, "_MEIPASS", self.meiPath, create=True),
        ]
        for patch in self._patches:
            patch.start()
        return self

    def __exit__(self, *excInfo):
        for patch in reversed(self._patches):
            patch.stop()
        return False


class TestCompoundSticking(unittest.TestCase):
    def setUp(self):
        self.kit = DrumKitFactory.getNamedDefaultKit()
        self.lilykit = lilypond.LilyKit(self.kit)
        self.indenter = lilypond.LilyIndenter()
        self.output = io.StringIO()
        self.indenter.setHandle(self.output)
        self.measure = Measure()
        counter = _REG.getCounterByName("Triplets")
        mc = MeasureCount()
        mc.addSimpleBeats(counter, 4)
        self.measure.setBeatCount(mc)

    def testCompoundSticking(self):
        self.measure.setAbove(0, "L")
        self.measure.setAbove(1, "R")
        self.measure.setAbove(2, "L")
        lilyMeasure = lilypond.LilyMeasure(self.measure, self.lilykit)
        lilyMeasure.sticking(self.indenter)
        output = self.output.getvalue().strip()
        self.assertEqual(output,
                         r'\new Lyrics \with { alignAboveContext = #"main" } \lyricmode { \tuplet 3/2 { L8 R8 L8 } " "4 " "4 " "4 }')

    def testCompoundStickingAtEndOfMeasure(self):
        self.measure.setAbove(9, "L")
        self.measure.setAbove(10, "R")
        self.measure.setAbove(11, "L")
        lilyMeasure = lilypond.LilyMeasure(self.measure, self.lilykit)
        lilyMeasure.sticking(self.indenter)
        output = self.output.getvalue().strip()
        self.assertEqual(output,
                         r'\new Lyrics \with { alignAboveContext = #"main" } \lyricmode { " "4 " "4 " "4 \tuplet 3/2 { L8 R8 L8 } }')


if __name__ == "__main__":
    unittest.main()
