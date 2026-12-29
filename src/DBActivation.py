# Copyright 2026 Ed3DTech
#
# This file is part of DrumScoreSheet.
#
# DrumScoreSheet is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
'''Machine-bound activation codes for packaged DrumScoreSheet builds.

The activation code for a computer is derived from a machine identifier and
an application secret:

    code = HMAC-SHA256(ACTIVATION_SECRET, machine_code)[:8]   -> XXXX-XXXX

The secret is NOT stored in this repository. ``build/build_windows.ps1``
writes ``src/DBActivationSecret.py`` (gitignored) from
``build/activation_secret.txt`` before packaging the installer, and
``build/keygen.py`` reads the same file to generate the codes sent to users.

Builds without a secret (running from source, Linux/macOS builds) are not
protected: they never ask for a code. This is a deterrence against casual
redistribution of the packaged installer, not a technical guarantee — the
source is GPLv3, so anyone can rebuild it without this check.
'''
import hashlib
import hmac
import os
import platform


def machineId():
    '''Return a stable identifier for this computer (uppercase text).'''
    if platform.system() == "Windows":
        try:
            import winreg
            with winreg.OpenKey(
                    winreg.HKEY_LOCAL_MACHINE,
                    r"SOFTWARE\Microsoft\Cryptography") as key:
                value, _ = winreg.QueryValueEx(key, "MachineGuid")
                if value:
                    return str(value).strip().upper()
        except OSError:
            pass
    try:
        if os.path.exists("/etc/machine-id"):
            with open("/etc/machine-id", "r", encoding="utf-8") as handle:
                value = handle.read().strip()
                if value:
                    return value.upper()
        if os.path.exists("/var/lib/dbus/machine-id"):
            with open("/var/lib/dbus/machine-id", "r",
                      encoding="utf-8") as handle:
                value = handle.read().strip()
                if value:
                    return value.upper()
    except OSError:
        pass
    return (platform.node() or "UNKNOWN").strip().upper()


def _secret():
    try:
        from DBActivationSecret import ACTIVATION_SECRET
        return str(ACTIVATION_SECRET).strip() or None
    except ImportError:
        value = os.environ.get("DSS_ACTIVATION_SECRET", "").strip()
        return value or None


def isProtected():
    '''True when this build carries an activation secret.'''
    return bool(_secret())


def cleanCode(text):
    return "".join(ch for ch in str(text).upper() if ch.isalnum())


def codeFor(machine_code=None):
    '''Return the activation code for a computer code, or None if unprotected.'''
    secret = _secret()
    if not secret:
        return None
    machine = str(machine_code or machineId()).strip().upper()
    digest = hmac.new(secret.encode("utf-8"), machine.encode("utf-8"),
                      hashlib.sha256).hexdigest().upper()
    return digest[:4] + "-" + digest[4:8]


def isValidCode(code, machine_code=None):
    expected = codeFor(machine_code)
    if expected is None:
        return True
    return hmac.compare_digest(cleanCode(code), cleanCode(expected))


def isActivated():
    if not isProtected():
        return True
    from PyQt5.QtCore import QSettings
    stored = QSettings().value("Activation/Code", "", type=str)
    return bool(stored) and isValidCode(stored)


def storeActivation(code):
    from PyQt5.QtCore import QSettings
    settings = QSettings()
    settings.setValue("Activation/Code", cleanCode(code))
    settings.sync()
