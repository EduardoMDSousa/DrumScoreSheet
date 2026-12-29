# Autosave and Backup

DrumScoreSheet protects unsaved work and keeps a copy of the previous version
of each score file.

---

## Autosave and recovery

While a score has unsaved changes, DrumScoreSheet writes a **recovery copy**
every 60 seconds to the application data folder:

| Platform | Folder |
|----------|--------|
| Windows | `%APPDATA%\Whatang Software\DrumScoreSheet\autosave\` (`recovery.brp`, `recovery.json`) |
| Linux | `~/.local/share/Whatang Software/DrumScoreSheet/autosave/` |

If DrumScoreSheet is closed unexpectedly (crash, power cut), the next start
shows a dialog:

> **Recover unsaved score?** — A score with unsaved changes was found from a
> previous session. … Do you want to recover it?

Choose **Yes** to reopen the recovered score (marked as unsaved, so *Save*
asks for a file name or overwrites the original) or **No** to discard it.

The recovery copy is removed automatically when:

- the score is saved (**File → Save** / **Save As**),
- DrumScoreSheet is closed normally, or
- the recovery question is answered with **No**.

---

## Rolling backup

Before an existing `.brp` file is overwritten, the previous version is copied
next to it as `<file>.brp.bak`.

The older **format backup** (File → Save on a score saved by an older
DrumScoreSheet/DrumBurp format) is still offered as before, using
`<file>.dbff<N>.bak`.

---

## Related

- [Getting Started](Getting-Started.md)
- [Installation](Installation.md)
