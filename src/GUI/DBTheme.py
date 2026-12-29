# Copyright 2026 Washington Indacochea Delgado
#
# This file is part of DrumBurp.
#
# DrumBurp is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
"""
Application theme helpers.
"""

import platform

from PyQt5.QtGui import QColor, QPalette

THEME_AUTO = "auto"
THEME_LIGHT = "light"
THEME_DARK = "dark"
THEME_MODES = (THEME_AUTO, THEME_LIGHT, THEME_DARK)


def normalise_theme_mode(mode):
    mode = (mode or "").strip().lower()
    if mode in THEME_MODES:
        return mode
    return THEME_AUTO


def _windows_apps_use_light_theme():
    try:
        import winreg
    except ImportError:
        return None
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        try:
            value, unused_type = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return bool(value)
        finally:
            winreg.CloseKey(key)
    except OSError:
        return None


def detect_system_dark_theme(app):
    if platform.system() == "Windows":
        uses_light = _windows_apps_use_light_theme()
        if uses_light is not None:
            return not uses_light
    window_colour = app.palette().color(QPalette.Window)
    return window_colour.lightness() < 128


def resolve_theme_mode(app, requested_mode):
    mode = normalise_theme_mode(requested_mode)
    if mode == THEME_DARK:
        return THEME_DARK
    if mode == THEME_LIGHT:
        return THEME_LIGHT
    if detect_system_dark_theme(app):
        return THEME_DARK
    return THEME_LIGHT


def _dark_palette():
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(32, 35, 39))
    palette.setColor(QPalette.WindowText, QColor(242, 246, 249))
    palette.setColor(QPalette.Base, QColor(20, 23, 26))
    palette.setColor(QPalette.AlternateBase, QColor(40, 44, 49))
    palette.setColor(QPalette.ToolTipBase, QColor(24, 27, 31))
    palette.setColor(QPalette.ToolTipText, QColor(242, 246, 249))
    palette.setColor(QPalette.Text, QColor(242, 246, 249))
    palette.setColor(QPalette.Button, QColor(48, 53, 59))
    palette.setColor(QPalette.ButtonText, QColor(242, 246, 249))
    palette.setColor(QPalette.BrightText, QColor(255, 92, 92))
    palette.setColor(QPalette.Link, QColor(110, 178, 235))
    palette.setColor(QPalette.Highlight, QColor(43, 179, 163))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    palette.setColor(QPalette.Light, QColor(90, 96, 104))
    palette.setColor(QPalette.Midlight, QColor(74, 80, 88))
    palette.setColor(QPalette.Mid, QColor(58, 63, 70))
    palette.setColor(QPalette.Dark, QColor(30, 33, 37))
    palette.setColor(QPalette.Shadow, QColor(12, 14, 16))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor(138, 146, 154))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText,
                     QColor(138, 146, 154))
    palette.setColor(QPalette.Disabled, QPalette.WindowText,
                     QColor(138, 146, 154))
    palette.setColor(QPalette.Disabled, QPalette.Highlight,
                     QColor(70, 76, 82))
    palette.setColor(QPalette.Disabled, QPalette.HighlightedText,
                     QColor(190, 196, 202))
    return palette


def _light_palette():
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(232, 237, 241))
    palette.setColor(QPalette.WindowText, QColor(16, 21, 26))
    palette.setColor(QPalette.Base, QColor(255, 255, 255))
    palette.setColor(QPalette.AlternateBase, QColor(220, 227, 233))
    palette.setColor(QPalette.ToolTipBase, QColor(255, 255, 255))
    palette.setColor(QPalette.ToolTipText, QColor(16, 21, 26))
    palette.setColor(QPalette.Text, QColor(16, 21, 26))
    palette.setColor(QPalette.Button, QColor(224, 231, 237))
    palette.setColor(QPalette.ButtonText, QColor(16, 21, 26))
    palette.setColor(QPalette.BrightText, QColor(190, 30, 30))
    palette.setColor(QPalette.Link, QColor(10, 92, 122))
    palette.setColor(QPalette.Highlight, QColor(9, 111, 115))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    palette.setColor(QPalette.Light, QColor(255, 255, 255))
    palette.setColor(QPalette.Midlight, QColor(214, 221, 228))
    palette.setColor(QPalette.Mid, QColor(186, 195, 204))
    palette.setColor(QPalette.Dark, QColor(140, 150, 160))
    palette.setColor(QPalette.Shadow, QColor(100, 110, 120))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor(120, 129, 138))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText,
                     QColor(120, 129, 138))
    palette.setColor(QPalette.Disabled, QPalette.WindowText,
                     QColor(120, 129, 138))
    return palette


_LIGHT_COLOURS = {
    "line": "#aeb9c4",
    "hover": "#d2dbe3",
    "accent": "#0a6f73",
    "accent-soft": "#c6e1e2",
    "base": "#ffffff",
    "button": "#e0e7ed",
    "tooltip-bg": "#ffffff",
    "tooltip-fg": "#10151a",
}

_DARK_COLOURS = {
    "line": "#4a525a",
    "hover": "#2e343a",
    "accent": "#3ecdb9",
    "accent-soft": "#224644",
    "base": "#14171a",
    "button": "#30353b",
    "tooltip-bg": "#181b1f",
    "tooltip-fg": "#f2f6f9",
}

_STYLESHEET_TEMPLATE = """
QToolTip {{
    color: {tooltip-fg};
    background-color: {tooltip-bg};
    border: 1px solid {line};
    border-radius: 5px;
    padding: 3px;
}}
QToolBar {{
    border: none;
    spacing: 4px;
    padding: 3px;
}}
QToolBar::separator {{
    width: 1px;
    background: {line};
    margin: 4px 6px;
}}
QToolButton {{
    border-radius: 6px;
    padding: 3px;
}}
QToolButton:hover {{
    background: {hover};
}}
QToolButton:pressed, QToolButton:checked {{
    background: {accent-soft};
}}
QPushButton {{
    border: 1px solid {line};
    border-radius: 6px;
    padding: 4px 12px;
    background: {button};
}}
QPushButton:hover {{
    background: {hover};
}}
QPushButton:pressed {{
    background: {accent-soft};
}}
QPushButton:default {{
    border-color: {accent};
}}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QTextEdit, QPlainTextEdit,
QListWidget, QTreeWidget {{
    border: 1px solid {line};
    border-radius: 5px;
    padding: 2px 4px;
    background: {base};
}}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus,
QTextEdit:focus, QPlainTextEdit:focus {{
    border: 1px solid {accent};
}}
QTabBar::tab {{
    padding: 5px 12px;
    margin-right: 2px;
    border: none;
    border-bottom: 2px solid transparent;
    background: transparent;
}}
QTabBar::tab:hover {{
    background: {hover};
}}
QTabBar::tab:selected {{
    color: {accent};
    border-bottom: 2px solid {accent};
    font-weight: 600;
}}
QGroupBox {{
    border: 1px solid {line};
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 6px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    color: {accent};
    font-weight: 600;
}}
QMenuBar {{
    background: transparent;
}}
QMenuBar::item {{
    padding: 4px 10px;
    border-radius: 5px;
    background: transparent;
}}
QMenuBar::item:selected {{
    background: {accent-soft};
}}
QMenu {{
    border: 1px solid {line};
    border-radius: 8px;
    padding: 4px;
}}
QMenu::item {{
    padding: 5px 22px 5px 12px;
    border-radius: 5px;
}}
QMenu::item:selected {{
    background: {accent-soft};
}}
QMenu::separator {{
    height: 1px;
    background: {line};
    margin: 4px 8px;
}}
QStatusBar {{
    border-top: 1px solid {line};
}}
QProgressBar {{
    border: 1px solid {line};
    border-radius: 6px;
    text-align: center;
}}
QProgressBar::chunk {{
    background: {accent};
    border-radius: 5px;
}}
"""


def _stylesheet(mode):
    colours = _DARK_COLOURS if mode == THEME_DARK else _LIGHT_COLOURS
    return _STYLESHEET_TEMPLATE.format(**colours)


def apply_theme(app, requested_mode):
    actual_mode = resolve_theme_mode(app, requested_mode)
    app.setStyle("Fusion")
    if actual_mode == THEME_DARK:
        app.setPalette(_dark_palette())
    else:
        app.setPalette(_light_palette())
    app.setStyleSheet(_stylesheet(actual_mode))
    app.setProperty("drumscoresheetThemeMode", actual_mode)
    return actual_mode
