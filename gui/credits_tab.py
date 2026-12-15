"""First tab, without a title: the credits as the cover, styled like the
titles of a film (as in CLAUDIA)."""

import html
import os

from qgis.PyQt.QtCore import QPointF, Qt
from qgis.PyQt.QtGui import QColor, QPainter, QPixmap
from qgis.PyQt.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton,
                                 QScrollArea, QVBoxLayout, QWidget)

from ..core.authors import AUTHORS
from ..core.i18n import tr
from .translatable import Translatable

PLUGIN_DIR = os.path.dirname(os.path.dirname(__file__))
PLUGINS_PAGE = "https://plugins.qgis.org/plugins/user/adanielibarra/admin"

CSS = """
p { color: #e8e8e8; }
.small { color: #9a9a9a; font-size: 9pt; letter-spacing: 3px; }
.role { color: #9a9a9a; font-size: 9pt; letter-spacing: 3px; }
.name { color: #ffffff; font-size: 16pt; font-weight: 600;
        letter-spacing: 2px; }
a { color: #ffd83a; text-decoration: none; }
"""
BACKGROUND = "#0a0a0a"
BUTTON = """
QPushButton { color: #e8e8e8; background: #1c1c1c; border: 1px solid #555555;
              border-radius: 14px; padding: 6px 20px; }
QPushButton:hover { border-color: #4dcdff; }
QPushButton:checked { color: #0a0a0a; background: #4dcdff;
                      border-color: #4dcdff; }
"""


def _pic(name, height):
    lab = QLabel()
    lab.setAlignment(Qt.AlignmentFlag.AlignCenter)
    pm = QPixmap(os.path.join(PLUGIN_DIR, *name.split("/")))
    if not pm.isNull():
        lab.setPixmap(pm.scaledToHeight(
            height, Qt.TransformationMode.SmoothTransformation))
    lab.setStyleSheet("background: transparent;")
    return lab


def mascot():
    """The logo with white behind the eye: its highlights are transparent
    and would vanish on a dark background. The file is not changed."""
    src = QPixmap(os.path.join(PLUGIN_DIR, "art", "logo.png"))
    out = QPixmap(src.size())
    out.fill(Qt.GlobalColor.transparent)
    qp = QPainter(out)
    k = src.width() / 1408.0
    qp.setPen(Qt.PenStyle.NoPen)
    qp.setBrush(QColor("#ffffff"))
    qp.drawEllipse(QPointF(528 * k, 638 * k), 80 * k, 80 * k)
    qp.drawPixmap(0, 0, src)
    qp.end()
    return out


class CreditsTab(QWidget, Translatable):
    def __init__(self, effect, parent=None):
        super().__init__(parent)
        self.effect = effect
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.Shape.NoFrame)
        sc.setStyleSheet("QScrollArea, #creditsPage { background: %s; }"
                         % BACKGROUND)
        page = QWidget()
        page.setObjectName("creditsPage")
        v = QVBoxLayout(page)
        v.setContentsMargins(16, 18, 16, 18)
        logos = QHBoxLayout()
        logos.addStretch(1)
        logos.addWidget(_pic("logos/uat.png", 40))
        logos.addSpacing(18)
        logos.addWidget(_pic("logos/fic.png", 40))
        logos.addStretch(1)
        v.addLayout(logos)
        v.addSpacing(14)
        self.top = self._text()
        v.addWidget(self.top)
        v.addSpacing(14)
        art = _pic("art/logo.png", 235)
        art.setPixmap(mascot().scaledToHeight(
            235, Qt.TransformationMode.SmoothTransformation))
        v.addWidget(art)
        v.addSpacing(14)
        self.body = self._text()
        v.addWidget(self.body)
        v.addSpacing(18)
        self.btn_fx = QPushButton()
        self.btn_fx.setCheckable(True)
        self.btn_fx.setChecked(effect.is_on())
        self.btn_fx.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_fx.setStyleSheet(BUTTON)
        self.btn_fx.toggled.connect(effect.set_on)
        effect.toggled.connect(self._fx_changed)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(self.btn_fx)
        row.addStretch(1)
        v.addLayout(row)
        v.addStretch(1)
        sc.setWidget(page)
        outer.addWidget(sc)
        self._t(lambda _: self.render(), "tab.credits")

    def _fx_changed(self, on):
        self.btn_fx.setChecked(on)
        self._fx_text()

    def _fx_text(self):
        self.btn_fx.setText(tr("fx.on" if self.effect.is_on() else "fx.off"))

    @staticmethod
    def _text():
        lab = QLabel()
        lab.setTextFormat(Qt.TextFormat.RichText)
        lab.setAlignment(Qt.AlignmentFlag.AlignHCenter
                         | Qt.AlignmentFlag.AlignTop)
        lab.setWordWrap(True)
        lab.setOpenExternalLinks(True)
        lab.setStyleSheet("background: transparent;")
        return lab

    def render(self):
        e = html.escape
        self._fx_text()
        self.top.setText('<style>%s</style><p class="small">%s</p>'
                         % (CSS, e(tr("cr.present"))))
        people = "\n".join('<p class="name">%s</p>'
                           % e(n.replace("-", " ").upper()) for n in AUTHORS)
        self.body.setText("""<style>%(css)s</style>
<p class="small">%(tagline)s</p>
<p>&nbsp;</p>
<p class="role">%(by)s</p>
%(people)s
<p>&nbsp;</p>
<p class="role">%(data)s</p>
<p><a href="https://power.larc.nasa.gov/">NASA POWER</a></p>
<p>&nbsp;</p>
<p class="role">%(other)s</p>
<p><a href="%(page)s">%(all)s</a></p>""" % {
            "css": CSS, "tagline": e(tr("cr.tagline")), "by": e(tr("cr.by")),
            "people": people, "data": e(tr("cr.data")),
            "other": e(tr("cr.other")), "page": PLUGINS_PAGE,
            "all": e(tr("cr.all"))})
