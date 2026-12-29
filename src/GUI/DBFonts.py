# Copyright 2015 Michael Thomas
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
Created on Jul 19, 2015

@author: Mike Thomas
'''

import os

from PyQt5.QtGui import QFontDatabase, QFont
import Data.FontOptions

_FONT_DIR = os.path.join(os.path.dirname(__file__), "fonts")

# (family name, file name in src/GUI/fonts, alias in DrumScoreSheet.qrc)
_FONTS = (("NotCourierSans", "NotCourierSans.otf", "ncs.otf"),
          ("Inconsolata", "Inconsolata.otf", "inconsolata.otf"),
          ("BPmono", "BPmono.ttf", "bpmono.ttf"),
          ("Liberation Mono", "LiberationMono-Regular.ttf", "liberation.otf"),
          ("Oxygen Mono", "OxygenMono-Regular.otf", "oxygen.otf"),
          ("Open Sans", "OpenSans-Regular.ttf", "opensans.ttf"),
          ("Montserrat", "Montserrat-Regular.ttf", "montserrat.ttf"),
          ("Noto Sans", "NotoSans-Regular.ttf", "notosans.ttf"),
          ("PT Sans", "PT_Sans-Web-Regular.ttf", "ptsans.ttf"),
          ("Raleway", "Raleway-Regular.ttf", "raleway.ttf"),
          ("Roboto", "Roboto-Regular.ttf", "roboto.ttf"))

_initialised = False


def _fontPaths(fontFile, resourceAlias):
    """Where a bundled font can be found.

    The fonts folder next to this module is used first (source checkouts and
    PyInstaller builds that ship the folder), then the copy compiled into the
    Qt resources as :/fonts/<alias>.
    """
    yield os.path.join(_FONT_DIR, fontFile)
    yield ":/fonts/%s" % resourceAlias


def initialiseFonts():
    global _initialised
    if _initialised:
        return
    # Make sure the Qt resources (:/fonts and :/Icons) are registered.
    try:
        from GUI import DrumScoreSheet_rc  # noqa: F401
    except ImportError:
        pass
    for fontName, fontFile, resourceAlias in _FONTS:
        for fontPath in _fontPaths(fontFile, resourceAlias):
            if not fontPath.startswith(":/") and not os.path.exists(fontPath):
                continue
            if QFontDatabase.addApplicationFont(fontPath) != -1:
                font = QFont(fontName)
                Data.FontOptions.FontOptions.addFont(fontName, font)
                break
        else:
            print("Could not load font %s" % fontName)
    _initialised = True
