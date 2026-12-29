'''Generate the DrumScoreSheet application icon.

Writes:
    src/GUI/Icons/drumscoresheet.png        (light theme)
    src/GUI/Icons/dark/drumscoresheet.png   (dark theme)
    src/GUI/Icons/drumscoresheet.ico        (Windows executable / installer)

Usage:
    python build/make_icon.py
'''
import os
import struct
import sys

from PyQt5.QtCore import QBuffer, QByteArray, QPointF, QRectF, Qt
from PyQt5.QtGui import (QColor, QGuiApplication, QImage, QLinearGradient,
                         QPainter, QPainterPath, QPen)

SIZE = 256


def drawIcon(dark=False):
    image = QImage(SIZE, SIZE, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing, True)

    gradient = QLinearGradient(0, 0, SIZE, SIZE)
    if dark:
        gradient.setColorAt(0.0, QColor("#235253"))
        gradient.setColorAt(1.0, QColor("#0c1b1f"))
    else:
        gradient.setColorAt(0.0, QColor("#17a5a8"))
        gradient.setColorAt(1.0, QColor("#0a5f6b"))
    path = QPainterPath()
    path.addRoundedRect(QRectF(8, 8, SIZE - 16, SIZE - 16), 52, 52)
    painter.fillPath(path, QLinearGradient(gradient))
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(0, 0, 0, 40))
    painter.drawRoundedRect(QRectF(52, 128, 160, 84), 30, 30)
    painter.fillPath(path, QLinearGradient(gradient))
    painter.setClipPath(path)

    # Drum shell
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(255, 255, 255, 58))
    painter.drawRoundedRect(QRectF(48, 118, 160, 88), 26, 26)
    # Drum head
    painter.setBrush(QColor(255, 255, 255, 240))
    painter.drawEllipse(QRectF(48, 88, 160, 72))
    # Rim
    painter.setPen(QPen(QColor(255, 255, 255, 255), 7))
    painter.setBrush(Qt.NoBrush)
    painter.drawEllipse(QRectF(48, 88, 160, 72))
    # Shell sides and bottom
    painter.setPen(QPen(QColor(255, 255, 255, 150), 6))
    painter.drawLine(QPointF(54, 124), QPointF(54, 172))
    painter.drawLine(QPointF(202, 124), QPointF(202, 172))
    painter.drawArc(QRectF(48, 146, 160, 78), 180 * 16, 180 * 16)
    # Drumsticks
    painter.setPen(QPen(QColor("#ffd166"), 13, Qt.SolidLine, Qt.RoundCap))
    painter.drawLine(QPointF(66, 42), QPointF(152, 120))
    painter.drawLine(QPointF(190, 42), QPointF(104, 120))
    painter.end()
    return image


def writeIco(image, path):
    '''Write a one-image .ico containing a PNG-compressed 256x256 frame.'''
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QBuffer.WriteOnly)
    image.save(buffer, "PNG")
    buffer.close()
    png = bytes(data)
    header = struct.pack("<HHH", 0, 1, 1)
    entry = struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(png), 22)
    with open(path, "wb") as handle:
        handle.write(header)
        handle.write(entry)
        handle.write(png)


def main():
    app = QGuiApplication(sys.argv)  # noqa: F841 (needed for QPainter)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    targets = (
        (False, os.path.join("src", "GUI", "Icons", "drumscoresheet.png")),
        (True, os.path.join("src", "GUI", "Icons", "dark",
                            "drumscoresheet.png")),
    )
    for dark, relative in targets:
        path = os.path.join(root, relative)
        if not drawIcon(dark).save(path, "PNG"):
            raise SystemExit("Could not write %s" % path)
        print("wrote", path)
    ico = os.path.join(root, "src", "GUI", "Icons", "drumscoresheet.ico")
    writeIco(drawIcon(False), ico)
    print("wrote", ico)


if __name__ == "__main__":
    main()
