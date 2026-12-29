# Copyright 2026 Ed3DTech
#
# This file is part of DrumScoreSheet.
# Released under the GNU GPLv3.
import unittest
from unittest import mock

import DBActivation


class TestActivation(unittest.TestCase):
    def testMachineId(self):
        self.assertTrue(DBActivation.machineId())

    def testUnprotectedWithoutSecret(self):
        with mock.patch.object(DBActivation, "_secret", return_value=None):
            self.assertFalse(DBActivation.isProtected())
            self.assertIsNone(DBActivation.codeFor("MACHINE-1"))
            self.assertTrue(DBActivation.isValidCode("anything", "MACHINE-1"))

    def testCodeGenerationAndValidation(self):
        with mock.patch.object(DBActivation, "_secret",
                               return_value="test-secret"):
            code = DBActivation.codeFor("MACHINE-1")
            self.assertRegex(code, r"^[0-9A-F]{4}-[0-9A-F]{4}$")
            self.assertTrue(DBActivation.isValidCode(code, "MACHINE-1"))
            self.assertTrue(DBActivation.isValidCode(
                code.lower().replace("-", " "), "MACHINE-1"))
            self.assertFalse(DBActivation.isValidCode("0000-0000",
                                                      "MACHINE-1"))
            self.assertFalse(DBActivation.isValidCode(code, "MACHINE-2"))


if __name__ == "__main__":
    unittest.main()
