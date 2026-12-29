#!/usr/bin/env python3
# Copyright 2026 Ed3DTech
#
# Small window to generate DrumScoreSheet activation codes.
# Reads the secret from activation_secret.txt next to the executable
# (or in build/), or from the DSS_ACTIVATION_SECRET environment variable.
import os
import sys
import tkinter as tk
from tkinter import messagebox

if getattr(sys, "frozen", False):
    HERE = os.path.dirname(os.path.abspath(sys.executable))
else:
    HERE = os.path.dirname(os.path.abspath(__file__))

SRC = os.path.join(HERE, "src")
if not os.path.isdir(SRC):
    SRC = os.path.join(os.path.dirname(HERE), "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import DBActivation  # noqa: E402


def readSecret():
    env = os.environ.get("DSS_ACTIVATION_SECRET", "").strip()
    if env:
        return env
    folders = [HERE]
    if not getattr(sys, "frozen", False):
        folders.append(os.path.join(os.path.dirname(HERE), "build"))
    for folder in folders:
        path = os.path.join(folder, "activation_secret.txt")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as handle:
                return handle.read().strip()
    return None


class KeygenWindow(object):
    def __init__(self, root):
        self.root = root
        root.title("DrumScoreSheet Keygen")
        root.geometry("560x260")
        root.minsize(480, 240)

        frame = tk.Frame(root, padx=12, pady=12)
        frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(frame, text="Computer code:").pack(anchor=tk.W)
        self.machine_var = tk.StringVar()
        machine_entry = tk.Entry(frame, textvariable=self.machine_var,
                                 font=("Consolas", 11))
        machine_entry.pack(fill=tk.X, pady=(0, 4))
        machine_entry.focus_set()

        generate_button = tk.Button(frame, text="Generate activation code",
                                    command=self.generate)
        generate_button.pack(anchor=tk.E, pady=(0, 10))

        tk.Label(frame, text="Activation code:").pack(anchor=tk.W)
        self.code_var = tk.StringVar()
        code_entry = tk.Entry(frame, textvariable=self.code_var,
                              font=("Consolas", 20, "bold"),
                              justify=tk.CENTER)
        code_entry.pack(fill=tk.X, pady=(0, 6))

        copy_button = tk.Button(frame, text="Copy activation code",
                                command=self.copyCode)
        copy_button.pack(anchor=tk.E)

        root.bind("<Return>", lambda event: self.generate())

        if readSecret() is None:
            messagebox.showwarning(
                "DrumScoreSheet Keygen",
                "activation_secret.txt was not found next to this program.")

    def generate(self):
        if readSecret() is None:
            messagebox.showerror(
                "DrumScoreSheet Keygen",
                "activation_secret.txt was not found next to this program.")
            return
        machine = self.machine_var.get().strip()
        if not machine:
            messagebox.showinfo("DrumScoreSheet Keygen",
                                "Type or paste the computer code first.")
            return
        os.environ.setdefault("DSS_ACTIVATION_SECRET", readSecret())
        code = DBActivation.codeFor(machine)
        self.code_var.set(code or "")

    def copyCode(self):
        code = self.code_var.get().strip()
        if not code:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(code)
        self.root.update()
        messagebox.showinfo("DrumScoreSheet Keygen",
                            "Activation code copied to the clipboard.")


def main():
    root = tk.Tk()
    KeygenWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
