"""Tab 3: two places with the same scale."""

from qgis.PyQt.QtWidgets import (QComboBox, QHBoxLayout, QHeaderView, QLabel,
                                 QTableWidget, QTableWidgetItem, QVBoxLayout,
                                 QWidget)

from ..core import world
from ..core.i18n import num, tr
from .chart import ChartWidget, limits
from .translatable import Translatable
from .ui import hint


class CompareTab(QWidget, Translatable):
    def __init__(self, dlg):
        super().__init__(dlg)
        self.dlg = dlg
        lay = QVBoxLayout(self)
        lay.addWidget(hint(self, "cp.hint"))
        row = QHBoxLayout()
        self.cbs, self.charts = [], []
        for key in ("cp.a", "cp.b"):
            col = QVBoxLayout()
            lab, cb, ch = QLabel(), QComboBox(), ChartWidget()
            self._t(lab.setText, key)
            for w in (lab, cb):
                col.addWidget(w)
            col.addWidget(ch, 1)
            cb.currentIndexChanged.connect(lambda *_: self.refresh())
            self.cbs.append(cb)
            self.charts.append(ch)
            row.addLayout(col, 1)
        lay.addLayout(row, 3)
        self.note = QLabel()
        self.note.setWordWrap(True)
        lay.addWidget(self.note)
        self.table = QTableWidget(0, 3)
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        lay.addWidget(self.table, 2)
        dlg.sitesChanged.connect(self.reload)
        dlg.optionsChanged.connect(self.refresh)
        self.reload()

    def reload(self):
        from .main_dialog import fill
        labels = self.dlg.labels()
        a, b = (cb.currentIndex() for cb in self.cbs)
        if len(labels) >= 2 and max(a, 0) == max(b, 0):
            a, b = len(labels) - 2, len(labels) - 1
        fill(self.cbs[0], labels, a)
        fill(self.cbs[1], labels, b)
        self.refresh()

    def refresh(self):
        self.table.setRowCount(0)
        if len(self.dlg.sites) < 2:
            for c in self.charts:
                c.show_site(None, None)
            self.note.setText(tr("cp.need"))
            return
        s = [self.dlg.sites[cb.currentIndex()] for cb in self.cbs]
        r = [self.dlg.result(x) for x in s]
        lim = limits(s, self.dlg.wl)
        for c, si, re in zip(self.charts, s, r):
            c.show_site(si, re, self.dlg.wl, lim)
        notes = []
        if s[0] is not s[1] and s[0].cell() == s[1].cell():
            notes.append(tr("cp.same", tr("cp.same.alt")
                            if s[0].corrected or s[1].corrected else ""))
        if (s[0].y0, s[0].y1) != (s[1].y0, s[1].y1):
            notes.append(tr("cp.period", "%d-%d" % (s[0].y0, s[0].y1),
                            "%d-%d" % (s[1].y0, s[1].y1)))
        self.note.setText(" ".join(notes))
        rows = [(tr("cp.t"), [x.t_mean for x in s], 1),
                (tr("cp.tc"), [min(x.t) for x in s], 1),
                (tr("cp.th"), [max(x.t) for x in s], 1),
                (tr("cp.osc"), [x.t_range for x in s], 1),
                (tr("cp.p"), [x.p_year for x in s], 0),
                (tr("cp.dry"), [sum(x.dry()) for x in s], 0),
                ("Köppen-Geiger", [world.full(x["kg"]) for x in r], None)]
        self.table.setRowCount(len(rows))
        self.table.setVerticalHeaderLabels([x[0] for x in rows])
        self.table.setHorizontalHeaderLabels([s[0].name, s[1].name,
                                              tr("cp.diff")])
        for i, (_, v, nd) in enumerate(rows):
            if nd is None:
                cells = [v[0], v[1], "=" if v[0] == v[1] else "≠"]
            else:
                d = v[1] - v[0]
                cells = [num(v[0], nd), num(v[1], nd),
                         ("+" if d > 0 else "") + num(d, nd)]
            for j, c in enumerate(cells):
                self.table.setItem(i, j, QTableWidgetItem(c))

    def _retranslate_extra(self):
        self.refresh()
