"""Dimetrodon effect: a family of dimetrodons that follows the cursor all
over QGIS.

Each animal is a tiny frameless window that lets every click through. They
only show while QGIS is the active application and only chase the cursor
inside QGIS windows. Off by default; when off there are no windows and no
timer.
"""

import math
import os

from qgis.PyQt.QtCore import QObject, QPoint, Qt, QTimer, pyqtSignal
from qgis.PyQt.QtGui import QCursor, QPainter, QPixmap, QTransform
from qgis.PyQt.QtWidgets import QApplication, QWidget

ICON = os.path.join(os.path.dirname(os.path.dirname(__file__)), "icon.png")
SIZES = (58, 48, 42, 36, 32, 28)  # the mother and her young, in pixels
FAST, SLOW = 25, 150              # ms between steps: running, resting
PAD = 5                           # room for the little jumps


class _Animal(QWidget):
    def __init__(self, size, left, right, parent):
        wt = Qt.WindowType
        super().__init__(parent, wt.Tool | wt.FramelessWindowHint
                         | wt.WindowStaysOnTopHint
                         | wt.WindowTransparentForInput
                         | wt.WindowDoesNotAcceptFocus
                         | wt.NoDropShadowWindowHint)
        wa = Qt.WidgetAttribute
        self.setAttribute(wa.WA_TranslucentBackground)
        self.setAttribute(wa.WA_TransparentForMouseEvents)
        self.setAttribute(wa.WA_ShowWithoutActivating)
        self.setAutoFillBackground(False)
        self.setStyleSheet("background: transparent; border: none;")
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.size_ = size
        self.setFixedSize(size, size + PAD)
        self.pics = (left, right)
        self.x = self.y = 0.0  # centre, in screen coordinates
        self.right = False
        self.phase = 0.0

    def place(self):
        self.move(QPoint(int(round(self.x - self.size_ / 2.0)),
                         int(round(self.y - self.size_ / 2.0))))

    def towards(self, tx, ty, gap):
        """One step towards a point, stopping at gap pixels. True if it
        moved."""
        dx, dy = tx - self.x, ty - self.y
        dist = math.hypot(dx, dy)
        if dist <= gap + 0.5:
            if self.phase:
                self.phase = 0.0  # feet on the ground
                self.update()
            return False
        step = min(dist - gap, max(1.5, (dist - gap) * 0.22))
        self.x += dx / dist * step
        self.y += dy / dist * step
        if abs(dx) > 3:
            self.right = dx > 0
        self.phase += 0.55
        self.place()
        self.update()
        return True

    def paintEvent(self, _ev):  # noqa: N802
        qp = QPainter(self)
        qp.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        hop = PAD * abs(math.sin(self.phase))
        qp.drawPixmap(0, int(round(PAD - hop)), self.size_, self.size_,
                      self.pics[1 if self.right else 0])
        qp.end()


class DimetrodonEffect(QObject):
    toggled = pyqtSignal(bool)

    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.animals = []
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._step)
        QApplication.instance().applicationStateChanged.connect(self._state)

    def is_on(self):
        return bool(self.animals)

    def set_on(self, on):
        if on == self.is_on():
            return
        if on:
            self._start()
        else:
            self._stop()
        self.toggled.emit(on)

    def _start(self):
        src = QPixmap(ICON)  # looks to the left
        flip = src.transformed(QTransform().scale(-1, 1))
        smooth = Qt.TransformationMode.SmoothTransformation
        keep = Qt.AspectRatioMode.KeepAspectRatio
        pos = QCursor.pos()
        for i, size in enumerate(SIZES):
            # twice the size: sharp on high resolution screens
            pics = [p.scaled(size * 2, size * 2, keep, smooth)
                    for p in (src, flip)]
            a = _Animal(size, pics[0], pics[1], self.window)
            a.x, a.y = pos.x() + 60.0 + 34 * i, pos.y() + 50.0
            a.place()
            a.show()
            self.animals.append(a)
        self.timer.start(FAST)

    def _stop(self):
        self.timer.stop()
        for a in self.animals:
            a.hide()
            a.deleteLater()
        self.animals = []

    def _state(self, state):
        """Another application in front: they hide and rest."""
        if not self.animals:
            return
        active = state == Qt.ApplicationState.ApplicationActive
        for a in self.animals:
            a.setVisible(active)
        if active:
            self.timer.start(FAST)
        else:
            self.timer.stop()

    def _inside(self, pos):
        return any(w.isVisible() and not w.isMinimized()
                   and not isinstance(w, _Animal)
                   and w.frameGeometry().contains(pos)
                   for w in QApplication.topLevelWidgets())

    def _step(self):
        pos = QCursor.pos()
        moved = False
        if self._inside(pos):
            # the first one stops beside the cursor, not under it
            tx, ty, gap = float(pos.x()), float(pos.y()) + 14, 48.0
            for a in self.animals:
                moved = a.towards(tx, ty, gap) or moved
                tx, ty, gap = a.x, a.y, a.size_ * 0.82
        wait = FAST if moved else SLOW
        if self.timer.interval() != wait:
            self.timer.setInterval(wait)

    def close(self):
        self._stop()
        try:
            QApplication.instance().applicationStateChanged.disconnect(
                self._state)
        except (TypeError, RuntimeError):
            pass
