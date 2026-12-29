# Internationalization (i18n)

DrumScoreSheet supports multiple languages via Qt Linguist.

---

## Changing the language

### From the menu (persistent)

Go to **Help → Language** and select a language. DrumScoreSheet will show a
message saying the change takes effect on the next launch. The preference
is saved automatically.

### From the command line (one session)

```bash
# Spanish
LANGUAGE=es ./run-drumscoresheet.sh
./run-drumscoresheet.sh --language es

# English (explicit)
./run-drumscoresheet.sh --language en

# Use system locale
./run-drumscoresheet.sh
```

---

## Available languages

| Code | Language |
|------|----------|
| `en` | English (built-in) |
| `pt_PT` | Português (Portugal) |
| `es` | Español (Spanish) |
| `de` | Deutsch (German) |
| `zh_TW` | 繁體中文 (Traditional Chinese) |

The Portuguese translation is used automatically when the system locale is
Portuguese (and for other Portuguese variants such as `pt_BR`).

---

## Score metadata and language

The title, artist, and tabber fields in a score are stored as literal text
inside the `.brp` file. The default values for **new scores** are
translated (e.g. "Sin titulo" in Spanish), but **existing files** keep
whatever text was stored when they were saved.

> **Example:** If you open a file that was created before the i18n update,
> the Lilypond preview will show "Untitled", "Unknown", and "Nobody" even
> when running in Spanish. To fix this, open
> **Score → Edit Score Properties** and update the fields manually.

---

## Adding a new language (for developers)

1. Add the new `.ts` file to `drumscoresheet.pro`:
   ```
   TRANSLATIONS = src/i18n/drumscoresheet_en.ts \
                  src/i18n/drumscoresheet_es.ts \
                  src/i18n/drumscoresheet_fr.ts
   ```
2. Run `pylupdate5 drumscoresheet.pro` — creates the new `.ts` file
3. Translate with Qt Linguist: `linguist src/i18n/drumscoresheet_fr.ts`
4. Compile: `lrelease src/i18n/drumscoresheet_fr.ts -qm src/i18n/drumscoresheet_fr.qm`
5. Test: `LANGUAGE=fr ./run-drumscoresheet.sh`

The translations live in `src/i18n/drumscoresheet_<code>.ts` and are compiled
to `.qm` files that are bundled with the application.

---

## Install translation tools

```bash
sudo apt install pyqt5-dev-tools qttools5-dev-tools
# provides: pylupdate5, lrelease, linguist
```
