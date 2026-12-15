"""Tab 4: files and the point layer."""

import os

from qgis.core import QgsProject
from qgis.gui import QgsFileWidget
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QCheckBox, QFormLayout, QHBoxLayout,
                                 QListWidget, QListWidgetItem,
                                 QPlainTextEdit, QPushButton, QVBoxLayout,
                                 QWidget)

from ..core import export
from ..core.i18n import tr
from .translatable import Translatable
from .ui import hint, legend, req_label

FORMATS = ("png", "svg", "pdf", "xlsx", "csv", "gpkg")


class ExportTab(QWidget, Translatable):
    def __init__(self, dlg):
        super().__init__(dlg)
        self.dlg = dlg
        lay = QVBoxLayout(self)
        lay.addWidget(req_label(self, "ex.which"))
        self.list = QListWidget()
        lay.addWidget(self.list, 1)
        self.chk = {}
        for f in FORMATS:
            c = QCheckBox()
            self._t(c.setText, "ex." + f)
            c.setChecked(f in ("png", "pdf", "xlsx"))
            lay.addWidget(c)
            self.chk[f] = c
        lay.addWidget(hint(self, "ex.hint"))
        form = QFormLayout()
        self.fw = QgsFileWidget()
        self.fw.setStorageMode(QgsFileWidget.StorageMode.GetDirectory)
        form.addRow(req_label(self, "ex.folder"), self.fw)
        lay.addLayout(form)
        row = QHBoxLayout()
        self.btn_layer, self.btn_run = QPushButton(), QPushButton()
        self._t(self.btn_layer.setText, "ex.layer")
        self._t(self.btn_run.setText, "ex.run")
        self.btn_layer.clicked.connect(lambda *_: self.add_layer())
        self.btn_run.clicked.connect(lambda *_: self.run())
        row.addWidget(self.btn_layer, 1)
        row.addWidget(self.btn_run, 1)
        lay.addLayout(row)
        lay.addWidget(legend(self))
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(130)
        lay.addWidget(self.log)
        dlg.sitesChanged.connect(self.reload)

    def reload(self):
        off = {id(self.list.item(i).data(Qt.ItemDataRole.UserRole))
               for i in range(self.list.count())
               if self.list.item(i).checkState() != Qt.CheckState.Checked}
        self.list.clear()
        for s, lab in zip(self.dlg.sites, self.dlg.labels()):
            it = QListWidgetItem(lab)
            it.setData(Qt.ItemDataRole.UserRole, s)
            it.setCheckState(Qt.CheckState.Unchecked if id(s) in off
                             else Qt.CheckState.Checked)
            self.list.addItem(it)

    def chosen(self):
        out = [self.list.item(i).data(Qt.ItemDataRole.UserRole)
               for i in range(self.list.count())
               if self.list.item(i).checkState() == Qt.CheckState.Checked]
        if not out:
            self.log.appendPlainText(tr("ex.err.none"))
        return out

    def add_layer(self):
        sites = self.chosen()
        if sites:
            vl = export.layer(sites, [self.dlg.result(s) for s in sites])
            QgsProject.instance().addMapLayer(vl)
            self.log.appendPlainText(tr("ex.added", len(sites)))

    def run(self):
        sites = self.chosen()
        if not sites:
            return
        fmts = [f for f in FORMATS if self.chk[f].isChecked()]
        folder = self.fw.filePath().strip()
        if not fmts:
            self.log.appendPlainText(tr("ex.err.format"))
            return
        if not folder or not os.path.isdir(folder):
            self.log.appendPlainText(tr("ex.err.folder"))
            return
        res = [self.dlg.result(s) for s in sites]
        wl = self.dlg.wl
        jobs = []
        for s, r, stem in zip(sites, res, export.unique_stems(sites)):
            for f, fn in (("png", export.png), ("svg", export.svg),
                          ("pdf", export.pdf)):
                if f in fmts:
                    jobs.append((stem + "." + f,
                                 lambda p, fn=fn, s=s, r=r: fn(p, s, r, wl)))
        if "xlsx" in fmts:
            jobs.append(("clima_o_rama.xlsx",
                         lambda p: export.excel(p, sites, res, wl)))
        if "csv" in fmts:
            jobs.append(("clima_o_rama.csv",
                         lambda p: export.csv_file(p, sites)))
        if "gpkg" in fmts:
            jobs.append(("clima_o_rama.gpkg",
                         lambda p: export.gpkg(p, sites, res)))
        for name, job in jobs:
            path = os.path.join(folder, name)
            try:
                job(path)
                self.log.appendPlainText(tr("ex.saved", path))
            except Exception as e:  # one bad file must not stop the rest
                self.log.appendPlainText(tr("pt.error", e))
