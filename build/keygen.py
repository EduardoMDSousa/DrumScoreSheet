#!/usr/bin/env python3
# Copyright 2026 Ed3DTech
#
# Generate DrumScoreSheet activation codes for a computer code.
#
# Usage:
#     python build/keygen.py                  # asks for a computer code
#     python build/keygen.py CODE1 CODE2 ...  # several codes at once
#
# The secret is read from build/activation_secret.txt (the same file used by
# build/build_windows.ps1 to bake the check into the installer) or from the
# DSS_ACTIVATION_SECRET environment variable. Never commit the secret file.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import DBActivation  # noqa: E402  (needs SRC on sys.path)


def readSecret():
    env = os.environ.get("DSS_ACTIVATION_SECRET", "").strip()
    if env:
        return env
    folders = []
    if getattr(sys, "frozen", False):
        folders.append(os.path.dirname(os.path.abspath(sys.executable)))
    folders.append(HERE)
    folders.append(os.path.join(os.path.dirname(HERE), "build"))
    for folder in folders:
        path = os.path.join(folder, "activation_secret.txt")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as handle:
                return handle.read().strip()
    sys.exit("activation_secret.txt not found — place a copy next to "
             "Keygen.exe (or in build/).")


def main():
    os.environ["DSS_ACTIVATION_SECRET"] = readSecret()
    codes = sys.argv[1:]
    if not codes:
        codes = [input("Computer code: ")]
    for machine in codes:
        machine = machine.strip()
        if not machine:
            continue
        print("%s -> %s" % (machine, DBActivation.codeFor(machine)))


if __name__ == "__main__":
    main()
