"""Tab 2: the climograph and the classification, step by step."""

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QPushButton,
                                 QSplitter, QTextBrowser, QVBoxLayout,
                                 QWidget)

from ..core.i18n import tr
from .chart import ChartWidget
from .translatable import Translatable


class ChartTab(QWidget, Translatable):
    def __init__(self, dlg):
        super().__init__(dlg)
        self.dlg = dlg
        lay = QVBoxLayout(self)
        r1, r2 = QHBoxLayout(), QHBoxLayout()
        self.cb_site, self.cb_style, self.cb_cd = (QComboBox(), QComboBox(),
                                                   QComboBox())
        self.btn_del = QPushButton()
        self._t(self.btn_del.setText, "ch.remove")
        self._add(r1, "ch.site", self.cb_site, 1)
        r1.addWidget(self.btn_del)
        self._add(r2, "ch.style", self.cb_style, 1)
        self._add(r2, "ch.cd", self.cb_cd, 1)
        lay.addLayout(r1)
        lay.addLayout(r2)
        sp = QSplitter(Qt.Orientation.Vertical)
        self.chart = ChartWidget()
        self.text = QTextBrowser()
        sp.addWidget(self.chart)
        sp.addWidget(self.text)
        sp.setSizes([520, 260])
        sp.setChildrenCollapsible(False)
        lay.addWidget(sp, 1)
        self._combos()
        self.cb_site.currentIndexChanged.connect(lambda *_: self.refresh())
        self.cb_style.currentIndexChanged.connect(self._options)
        self.cb_cd.currentIndexChanged.connect(self._options)
        self.btn_del.clicked.connect(
            lambda *_: self.dlg.remove_site(self.cb_site.currentIndex()))
        dlg.sitesChanged.connect(self.reload)
        self.reload()

    def _add(self, row, key, widget, stretch):
        lab = QLabel()
        self._t(lab.setText, key)
        row.addWidget(lab)
        row.addWidget(widget, stretch)

    def _combos(self):
        from .main_dialog import fill
        fill(self.cb_style, [tr("ch.bars"), tr("ch.wl")], int(self.dlg.wl))
        fill(self.cb_cd, [tr("ch.cd0"), tr("ch.cd3")], int(self.dlg.cd < 0))

    def _options(self, *_):
        self.dlg.wl = self.cb_style.currentIndex() == 1
        self.dlg.cd = -3.0 if self.cb_cd.currentIndex() == 1 else 0.0
        self.refresh()
        self.dlg.optionsChanged.emit()

    def select(self, i):
        self.cb_site.setCurrentIndex(i)

    def reload(self):
        from .main_dialog import fill
        fill(self.cb_site, self.dlg.labels(), self.cb_site.currentIndex())
        self.refresh()

    def refresh(self):
        i = self.cb_site.currentIndex()
        self.btn_del.setEnabled(i >= 0)
        if i < 0 or i >= len(self.dlg.sites):
            self.chart.show_site(None, None)
            self.text.clear()
            return
        from ..core.export import steps_html, table_html
        site = self.dlg.sites[i]
        res = self.dlg.result(site)
        self.chart.show_site(site, res, self.dlg.wl)
        self.text.setHtml(table_html(site) + steps_html(res, site))

    def _retranslate_extra(self):
        self._combos()
        self.refresh()
