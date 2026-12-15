"""Single window: cover (credits), home, point, climograph, compare,
export."""

import os

from qgis.PyQt.QtCore import pyqtSignal
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QDialog, QTabWidget, QVBoxLayout

from ..core import classes, i18n
from ..core.i18n import tr
from .chart_tab import ChartTab
from .compare_tab import CompareTab
from .credits_tab import CreditsTab
from .export_tab import ExportTab
from .home_tab import HomeTab
from .point_tab import PointTab

# The credits are the cover: first tab, no title, only the icon
TAB_KEYS = (None, "tab.home", "tab.point", "tab.chart", "tab.compare",
            "tab.export")
ICON = os.path.join(os.path.dirname(os.path.dirname(__file__)), "icon.png")


class ClimaDialog(QDialog):
    sitesChanged = pyqtSignal()    # places added or removed
    optionsChanged = pyqtSignal()  # style or C/D limit

    def __init__(self, iface, effect, parent=None):
        i18n.set_lang(i18n.default_lang())
        super().__init__(parent)
        self.resize(860, 900)
        self.sites = []
        self.wl = False
        self.cd = 0.0
        self.tabs = QTabWidget()
        self.credits = CreditsTab(effect, self)
        self.home = HomeTab(self)
        self.point = PointTab(iface, self)
        self.chart = ChartTab(self)
        self.compare = CompareTab(self)
        self.export = ExportTab(self)
        self.pages = (self.credits, self.home, self.point, self.chart,
                      self.compare, self.export)
        for w in self.pages:
            self.tabs.addTab(w, "")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.addWidget(self.tabs)
        self._titles()
        self.home.languageChanged.connect(self._retranslate)

    def result(self, site):
        return classes.run(site, self.cd)

    def add_site(self, site):
        self.sites.append(site)
        self.sitesChanged.emit()
        self.chart.select(len(self.sites) - 1)
        self.tabs.setCurrentWidget(self.chart)

    def remove_site(self, i):
        if 0 <= i < len(self.sites):
            del self.sites[i]
            self.sitesChanged.emit()

    def labels(self):
        return ["%d · %s (%d-%d)" % (i + 1, s.name, s.y0, s.y1)
                for i, s in enumerate(self.sites)]

    def _titles(self):
        self.setWindowTitle("Clima-o-rama")
        for n, key in enumerate(TAB_KEYS):
            self.tabs.setTabText(n, tr(key) if key else "")
        self.tabs.setTabIcon(0, QIcon(ICON))
        self.tabs.setTabToolTip(0, tr("tab.credits"))

    def _retranslate(self, _code=None):
        self._titles()
        for w in self.pages:
            w.retranslate()

    def cleanup(self):
        self.point.cleanup()

    def closeEvent(self, ev):  # noqa: N802
        self.point.clear_marks()
        super().closeEvent(ev)

    def reject(self):  # Esc closes without going through closeEvent
        self.point.clear_marks()
        super().reject()


def fill(combo, labels, index):
    """Reload a combo box without firing its signal."""
    combo.blockSignals(True)
    combo.clear()
    combo.addItems(labels)
    if labels:
        combo.setCurrentIndex(max(0, min(index, len(labels) - 1)))
    combo.blockSignals(False)
