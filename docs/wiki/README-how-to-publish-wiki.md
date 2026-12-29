# Manual and GitHub Wiki

The manual pages in this `docs/wiki/` folder are the source of truth.

The application opens the manual through **Help → Online Manual**, which uses
`DOCS_URL` from `src/ProjectInfo.py`:

```
https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Home.md
```

Because the pages use relative Markdown links (`[Getting Started](Getting-Started.md)`),
the manual renders correctly directly on GitHub — no extra setup is needed.

---

## Wiki pages

| File in `docs/wiki/` | GitHub page |
|----------------------|-------------|
| `Home.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Home.md |
| `Differences-from-DrumBurp.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Differences-from-DrumBurp.md |
| `Installation.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Installation.md |
| `Getting-Started.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Getting-Started.md |
| `Score-Properties-and-Metadata.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Score-Properties-and-Metadata.md |
| `Measure-Counts.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Measure-Counts.md |
| `Drum-Kit-Editor.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Drum-Kit-Editor.md |
| `Lilypond-Export.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Lilypond-Export.md |
| `MIDI-Playback.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/MIDI-Playback.md |
| `ASCII-Export.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/ASCII-Export.md |
| `Internationalization.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Internationalization.md |
| `Keyboard-Shortcuts.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Keyboard-Shortcuts.md |
| `Building-from-Source.md` | https://github.com/EduardoMDSousa/DrumScoreSheet/blob/main/docs/wiki/Building-from-Source.md |

---

## Copying the pages to the GitHub Wiki (optional)

The wiki at <https://github.com/EduardoMDSousa/DrumScoreSheet/wiki> is empty
until the first page is created. To mirror these pages there:

```bash
git clone https://github.com/EduardoMDSousa/DrumScoreSheet.wiki.git
cd DrumScoreSheet.wiki
cp ../DrumScoreSheet/docs/wiki/*.md .
git add .
git commit -m "Add manual pages"
git push
```

Note that GitHub wiki pages use `[[Page Name]]` links rather than relative
`.md` links; if the wiki becomes the main manual, convert the links and set
`DOCS_URL` in `src/ProjectInfo.py` to `WIKI_URL`.

---

## Editing

1. Edit the `.md` file in `docs/wiki/` here.
2. Commit and push — the change is live on GitHub immediately.
3. If the pages were mirrored to the wiki, copy the file there as well.
