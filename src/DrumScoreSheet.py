# Copyright 2011-12 Michael Thomas
#
# See www.whatang.org for more information.
#
# This file is part of DrumBurp.
#
# DrumBurp is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# DrumBurp is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with DrumBurp.  If not, see <http://www.gnu.org/licenses/>
'''
Created on 31 Jul 2010

@author: Mike Thomas
'''
import sys
import argparse
from PyQt5.QtWidgets import QApplication
from DBVersion import APPNAME, DB_VERSION


def _exportScore(filename, exportFormat, output=None):
    '''Export a score file from the command line.

    exportFormat is one of 'pdf', 'ps', 'png', 'txt' or 'mid'.
    output is an optional base name or folder; by default the result is
    written next to the score file. Returns an exit code.
    '''
    import io
    import os
    from Data.ScoreSerializer import ScoreSerializer

    if not os.path.exists(filename):
        print("Score file not found: %s" % filename)
        return 1
    base = os.path.splitext(filename)[0]
    if output:
        if os.path.isdir(output):
            base = os.path.join(output, os.path.basename(base))
        else:
            base = os.path.splitext(output)[0]
    try:
        score = ScoreSerializer.loadScore(filename)
    except Exception as exc:
        print("Could not read %s: %s" % (filename, exc))
        return 1
    exportFormat = exportFormat.lower()
    if exportFormat == "txt":
        from Data.ASCIISettings import ASCIISettings
        from Notation import AsciiExport
        outPath = base + ".txt"
        with open(outPath, "w", encoding="utf-8") as handle:
            AsciiExport.Exporter(score, ASCIISettings(), False).export(handle)
        print("Exported %s" % outPath)
        return 0
    if exportFormat == "mid":
        from GUI import DBMidi
        outPath = base + ".mid"
        with open(outPath, "wb") as handle:
            DBMidi.exportMidi(score.iterMeasuresWithRepeats(), score, handle)
        print("Exported %s" % outPath)
        return 0
    if exportFormat in ("pdf", "ps", "png"):
        from Notation.lilypond import (LilypondScore, LilypondProblem,
                                       findLilyPath)
        from GUI.LilypondExporter import LilypondExporter
        lilyPath = findLilyPath()
        if not lilyPath:
            print("LilyPond was not found")
            return 1
        buffer = io.StringIO()
        try:
            LilypondScore(score).write(buffer)
        except LilypondProblem as exc:
            print("Cannot export LilyPond: %s" % exc)
            return 1
        exporter = LilypondExporter(buffer.getvalue(), base + ".ly",
                                    lilyPath, exportFormat)
        exporter.run()
        if exporter.get_status() == exporter.SUCCESS:
            print("Exported %s with LilyPond (%s)" % (base, lilyPath))
            return 0
        print("LilyPond failed (return code %s)" % exporter.returnCode)
        return 1
    print("Unknown export format: %s" % exportFormat)
    return 1


def _transcribeAudio(audioFile, bpm=120, output=None, isolate=False):
    '''Transcribe a drum recording to a .brp score file (command line).

    Returns an exit code.
    '''
    import os
    from Data import AudioImport
    from Data.ScoreSerializer import ScoreSerializer

    if not os.path.exists(audioFile):
        print("Audio file not found: %s" % audioFile)
        return 1
    if output:
        if os.path.isdir(output):
            name = os.path.splitext(os.path.basename(audioFile))[0] + ".brp"
            outPath = os.path.join(output, name)
        elif output.lower().endswith(".brp"):
            outPath = output
        else:
            outPath = output + ".brp"
    else:
        outPath = os.path.splitext(audioFile)[0] + ".brp"
    try:
        score, unmapped = AudioImport.transcribeToScore(
            audioFile, bpm=bpm, isolatePercussion=isolate)
    except AudioImport.AudioImportError as exc:
        print("Could not transcribe %s: %s" % (audioFile, exc))
        return 1
    ScoreSerializer.saveScore(score, outPath)
    if unmapped:
        print("Skipped notes not in the kit: %s"
              % ", ".join(str(n) for n in sorted(unmapped)))
    print("Transcribed %s -> %s" % (audioFile, outPath))
    return 0


def main():
    import ctypes
    from PyQt5.QtCore import QSettings
    parser = argparse.ArgumentParser()
    parser.add_argument('--virgin', action='store_true')
    parser.add_argument('--pyinstaller-test', action='store_true')
    parser.add_argument('--language', dest='language', default=None,
                        help='Force a specific UI language (e.g. es, fr, de)')
    parser.add_argument('--check-lilypond', dest='check_lilypond', nargs='?',
                        const='-', default=None, metavar='FILE',
                        help='Report the LilyPond executable that would be used '
                             'and exit. The path is also written to FILE when '
                             'given. Exit code 0 means a LilyPond was found.')
    parser.add_argument('--check-fonts', dest='check_fonts', nargs='?',
                        const='-', default=None, metavar='FILE',
                        help='Report the fonts bundled with the application and '
                             'exit. The list is also written to FILE when given. '
                             'Exit code 0 means every font was loaded.')
    parser.add_argument('--export', dest='export', default=None, metavar='FORMAT',
                        choices=['pdf', 'ps', 'png', 'txt', 'mid'],
                        help='Export the score given as FILENAME to FORMAT and '
                             'exit (pdf, ps and png use LilyPond)')
    parser.add_argument('--output', dest='output', default=None, metavar='PATH',
                        help='Base name or folder for --export '
                             '(default: next to the score file)')
    parser.add_argument('--transcribe', dest='transcribe', default=None,
                        metavar='AUDIO',
                        help='Transcribe a WAV/MP3/OGG/FLAC drum recording to a '
                             '.brp score file and exit (experimental)')
    parser.add_argument('--bpm', dest='bpm', type=int, default=120,
                        help='Tempo used by --transcribe (default 120)')
    parser.add_argument('--isolate-percussion', dest='isolate_percussion',
                        action='store_true',
                        help='Isolate percussion before transcribing (better '
                             'on a full mix, slower)')
    parser.add_argument('filename', nargs='?')
    opts = parser.parse_args()
    if opts.pyinstaller_test:
        sys.exit(0)
    if opts.check_lilypond is not None:
        from Notation.lilypond import findLilyPath
        lilyPath = findLilyPath()
        if opts.check_lilypond != '-':
            with open(opts.check_lilypond, 'w') as handle:
                handle.write(lilyPath or '')
        if sys.stdout is not None:
            print(lilyPath)
        sys.exit(0 if lilyPath else 1)
    if opts.export is not None:
        if not opts.filename:
            parser.error("--export needs a score file")
        from PyQt5.QtCore import QCoreApplication
        cliApp = QCoreApplication(sys.argv)
        cliApp.setOrganizationName("Whatang Software")
        cliApp.setApplicationName(APPNAME)
        sys.exit(_exportScore(opts.filename, opts.export, opts.output))
    if opts.transcribe is not None:
        from PyQt5.QtCore import QCoreApplication
        cliApp = QCoreApplication(sys.argv)
        cliApp.setOrganizationName("Whatang Software")
        cliApp.setApplicationName(APPNAME)
        sys.exit(_transcribeAudio(opts.transcribe, opts.bpm, opts.output,
                                  opts.isolate_percussion))
    filename = opts.filename
    myappid = 'Whatang.DrumScoreSheet'
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
    except AttributeError:
        pass
    app = QApplication(sys.argv)
    app.setOrganizationName("Whatang Software")
    app.setOrganizationDomain("whatang.org")
    app.setApplicationName(APPNAME)
    if opts.check_fonts is not None:
        import GUI.DBFonts
        import Data.FontOptions
        GUI.DBFonts.initialiseFonts()
        names = sorted(name for name, _font in
                       Data.FontOptions.FontOptions.iterAllowedFonts())
        expected = sorted(name for name, _file, _alias in GUI.DBFonts._FONTS)
        report = "\n".join(names)
        if opts.check_fonts != '-':
            with open(opts.check_fonts, 'w') as handle:
                handle.write(report)
        if sys.stdout is not None:
            print(report)
        sys.exit(0 if names == expected else 1)
    theme_mode = QSettings().value("ThemeMode", "auto", type=str)
    from GUI.DBTheme import apply_theme
    apply_theme(app, theme_mode)

    # Determine language: CLI flag > QSettings > LANGUAGE env var > system locale.
    # QSettings must be read after setOrganizationName/setApplicationName.
    language = opts.language
    if language is None:
        from PyQt5.QtCore import QSettings
        settings = QSettings()
        saved = settings.value("Language", "", type=str)
        if saved:
            language = saved  # use the language saved via the Help > Language menu

    # Install translation before any UI is created.
    from i18n.i18n import install_translator
    install_translator(app, language=language)

    # Activation code (only enforced in packaged builds that include a secret).
    import DBActivation
    if DBActivation.isProtected() and not DBActivation.isActivated():
        from GUI.QActivationDialog import QActivationDialog
        activationDialog = QActivationDialog()
        if not activationDialog.exec_():
            sys.exit(0)

    import GUI.DBFonts
    import GUI.DBIcons
    import GUI.DBMainwindow
    import GUI.DBStartupDialog
    GUI.DBIcons.initialiseIcons()
    GUI.DBFonts.initialiseFonts()
    app.setWindowIcon(GUI.DBIcons.getIcon("drumscoresheet"))
    startupSettings = QSettings()
    hideStartupDialog = startupSettings.value("HideStartupDialog", False,
                                              type=bool)
    if opts.virgin:
        hideStartupDialog = False
    if not hideStartupDialog:
        splash = GUI.DBStartupDialog.DBStartupDialog(DB_VERSION)
        splash.exec()
    mainWindow = GUI.DBMainwindow.DrumScoreSheet(fakeStartup=opts.virgin,
                                           filename=filename)
    mainWindow.setWindowTitle("%s v%s (By Ed3DTech)"
                              % (APPNAME, DB_VERSION))
    mainWindow.show()
    app.exec()


if __name__ == '__main__':
    main()
