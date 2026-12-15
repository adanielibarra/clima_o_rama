"""Tab 1: the place, the period and the optional elevation correction."""

import copy
import datetime
import math

from qgis.core import (Qgis, QgsApplication, QgsCoordinateReferenceSystem,
                       QgsCoordinateTransform, QgsGeometry, QgsPointXY,
                       QgsProject, QgsRectangle, QgsWkbTypes)
from qgis.gui import (QgsMapLayerComboBox, QgsMapToolEmitPoint, QgsRubberBand,
                      QgsVertexMarker)
from qgis.PyQt.QtCore import Qt, QTimer, pyqtSignal
from qgis.PyQt.QtGui import QColor, QIcon, QPixmap
from qgis.PyQt.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox,
                                 QFormLayout, QGroupBox, QHBoxLayout, QLabel,
                                 QLineEdit, QPushButton, QSpinBox,
                                 QVBoxLayout, QWidget)

from ..core import places, power, world
from ..core.climate import LAPSE, cell_of, wrap_lon
from ..core.i18n import num, tr
from ..core.task import ElevationTask, FetchTask
from .translatable import Translatable
from .ui import RunBar, Sections, go_to, req_label


def _polygon_type():
    gt = getattr(Qgis, "GeometryType", None)  # QGIS 3.30 or later
    if gt is not None and hasattr(gt, "Polygon"):
        return gt.Polygon
    return QgsWkbTypes.PolygonGeometry


def _raster_filter():
    lf = getattr(Qgis, "LayerFilter", None)  # QGIS 3.34 or later
    if lf is not None and hasattr(lf, "RasterLayer"):
        return lf.RasterLayer
    from qgis.core import QgsMapLayerProxyModel
    return QgsMapLayerProxyModel.RasterLayer


class PickTool(QgsMapToolEmitPoint):
    escaped = pyqtSignal()

    def keyPressEvent(self, ev):  # noqa: N802
        if ev.key() == Qt.Key.Key_Escape:
            ev.accept()
            self.escaped.emit()


class PointTab(QWidget, Translatable):
    def __init__(self, iface, dlg):
        super().__init__(dlg)
        self.iface, self.dlg = iface, dlg
        self.canvas = iface.mapCanvas()
        self.task = None
        self.cache = {}
        self.tool = None
        self.old_tool = None
        self.band = self.mark = None
        self.auto_name = ""
        self.z_task = None
        self.z_auto = None       # last automatic elevation, and its state
        self.z_state = "wait"    # wait, ok, none
        self.timer = QTimer(self)  # typing: ask when the hand stops
        self.timer.setSingleShot(True)
        self.timer.setInterval(900)
        self.timer.timeout.connect(self.ask_elevation)
        lay = QVBoxLayout(self)
        self.sec = Sections(self)
        lay.addWidget(self.sec, 1)
        self._place()
        self._period()
        self._altitude()
        self.bar = RunBar(self, lay, "pt.run", self.run, self.cancel)
        c = self._transform(to_wgs=True).transform(self.canvas.center())
        if self.canvas.layerCount() and abs(c.y()) <= 90:
            self.sp_lat.setValue(c.y())
            self.sp_lon.setValue(wrap_lon(c.x()))
        else:  # empty project: Ciudad Victoria
            self.sp_lat.setValue(23.7369)
            self.sp_lon.setValue(-99.1411)
        self._next_name()
        self._cell_text()

    # ---- sections
    def _place(self):
        v = self.sec.page("pt.sec.place", "pt.sec.place.hint", True)
        self.btn_pick = QPushButton()
        self.btn_pick.setMinimumHeight(38)
        self._t(self.btn_pick.setText, "pt.pick")
        self.btn_pick.clicked.connect(lambda *_: self.pick())
        v.addWidget(self.btn_pick)
        form = QFormLayout()
        self.ed_name = QLineEdit()
        form.addRow(req_label(self, "pt.name"), self.ed_name)
        self.sp_lat = self._spin(-90, 90)
        self.sp_lon = self._spin(-180, 180)
        form.addRow(req_label(self, "pt.lat"), self.sp_lat)
        form.addRow(req_label(self, "pt.lon"), self.sp_lon)
        v.addLayout(form)
        row = QHBoxLayout()
        self.lb_cell = QLabel()
        self.btn_show = QPushButton()
        self._t(self.btn_show.setText, "pt.show")
        self.btn_show.clicked.connect(lambda *_: self.show_marks(True))
        row.addWidget(self.lb_cell, 1)
        row.addWidget(self.btn_show)
        v.addLayout(row)
        self.lb_z = QLabel()
        v.addWidget(self.lb_z)
        v.addSpacing(10)
        box = QGroupBox()
        self._t(box.setTitle, "pt.world")
        bl = QVBoxLayout(box)
        lab = QLabel()
        lab.setWordWrap(True)
        self._t(lab.setText, "pt.world.hint")
        bl.addWidget(lab)
        row = QHBoxLayout()
        self.cb_world = QComboBox()
        self.btn_world = QPushButton()
        self._t(self.btn_world.setText, "pt.world.btn")
        self.btn_world.clicked.connect(lambda *_: self.run_example())
        row.addWidget(self.cb_world, 1)
        row.addWidget(self.btn_world)
        bl.addLayout(row)
        v.addWidget(box)
        v.addStretch(1)
        self._fill_world()
        for s in (self.sp_lat, self.sp_lon):
            s.valueChanged.connect(self._moved)

    @staticmethod
    def _spin(lo, hi):
        s = QDoubleSpinBox()
        s.setDecimals(5)
        s.setRange(lo, hi)
        s.setSuffix("°")
        return s

    def _period(self):
        v = self.sec.page("pt.sec.period", "pt.sec.period.hint", True)
        form = QFormLayout()
        last = datetime.date.today().year - 1
        self.sp_y0, self.sp_y1 = QSpinBox(), QSpinBox()
        for s, val in ((self.sp_y0, 1991), (self.sp_y1, 2020)):
            s.setRange(power.FIRST_YEAR, last)
            s.setValue(val)
        form.addRow(req_label(self, "pt.from"), self.sp_y0)
        form.addRow(req_label(self, "pt.to"), self.sp_y1)
        v.addLayout(form)
        v.addStretch(1)

    def _altitude(self):
        v = self.sec.page("pt.sec.alt", "pt.sec.alt.hint")
        self.lb_z2 = QLabel()
        v.addWidget(self.lb_z2)
        self.chk_man = QCheckBox()
        self._t(self.chk_man.setText, "pt.man")
        v.addWidget(self.chk_man)
        self.box_man = QWidget()
        form = QFormLayout(self.box_man)
        self.sp_z = QDoubleSpinBox()
        self.sp_z.setRange(-450, 8900)
        self.sp_z.setDecimals(0)
        self.sp_z.setSuffix(" m")
        self.cb_dem = QgsMapLayerComboBox()
        self.cb_dem.setFilters(_raster_filter())
        self.cb_dem.setAllowEmptyLayer(True)
        self.btn_dem = QPushButton()
        self._t(self.btn_dem.setText, "pt.dem.btn")
        self.btn_dem.clicked.connect(lambda *_: self.read_dem())
        row = QHBoxLayout()
        row.addWidget(self.cb_dem, 1)
        row.addWidget(self.btn_dem)
        form.addRow(self._label("pt.z"), self.sp_z)
        form.addRow(self._label("pt.dem"), row)
        v.addWidget(self.box_man)
        self.box_man.setEnabled(False)
        self.chk_man.toggled.connect(self.box_man.setEnabled)
        v.addSpacing(10)
        self.chk_alt = QCheckBox()
        self._t(self.chk_alt.setText, "pt.alt")
        v.addWidget(self.chk_alt)
        self.box_alt = QWidget()
        form = QFormLayout(self.box_alt)
        self.sp_lapse = QDoubleSpinBox()
        self.sp_lapse.setRange(0, 12)
        self.sp_lapse.setSingleStep(0.1)
        self.sp_lapse.setValue(LAPSE)
        self.sp_lapse.setSuffix(" °C/km")
        form.addRow(self._label("pt.lapse"), self.sp_lapse)
        v.addWidget(self.box_alt)
        v.addStretch(1)
        self.box_alt.setEnabled(False)
        self.chk_alt.toggled.connect(self.box_alt.setEnabled)

    def _label(self, key):
        lab = QLabel()
        self._t(lab.setText, key)
        return lab

    def _retranslate_extra(self):
        self.sec.retranslate()
        self._cell_text()
        self._z_text()
        self._fill_world()
        self._next_name()

    # ---- small things
    def _fill_world(self):
        i = max(0, self.cb_world.currentIndex())
        self.cb_world.clear()
        for code in world.TYPES:
            pm = QPixmap(16, 16)
            pm.fill(QColor(world.colour(code)))
            self.cb_world.addItem(QIcon(pm), "%s · %s" % (
                world.full(code), world.example(code)[0]), code)
        self.cb_world.setCurrentIndex(i)

    def _moved(self, *_):
        self._cell_text()
        self.z_auto, self.z_state = None, "wait"
        self._z_text()
        self.timer.start()

    def _z_text(self):
        text = {"wait": tr("pt.z.wait"), "none": tr("pt.z.none")}.get(
            self.z_state) or tr("pt.z.ok", num(self.z_auto, 0))
        self.lb_z.setText(text)
        self.lb_z2.setText(text)

    def ask_elevation(self):
        """Elevation of the place, on its own, in the background."""
        self.timer.stop()
        self._next_name()
        if self.z_task is not None:  # one at a time; ask again after it
            return
        self.z_task = ElevationTask(self.sp_lat.value(), self.sp_lon.value())
        self.z_task.taskCompleted.connect(self._elevation_done)
        self.z_task.taskTerminated.connect(self._elevation_done)
        QgsApplication.taskManager().addTask(self.z_task)

    def _elevation_done(self):
        task, self.z_task = self.z_task, None
        if task is None:
            return
        here = (self.sp_lat.value(), self.sp_lon.value())
        if (task.lat, task.lon) != here:  # the point moved meanwhile
            self.ask_elevation()
            return
        self._set_z(task.z)

    def _set_z(self, z):
        self.z_auto, self.z_state = z, "none" if z is None else "ok"
        self._z_text()

    def _next_name(self):
        """Nearest town, unless the person has typed a name."""
        if self.ed_name.text().strip() in ("", self.auto_name):
            self.auto_name = places.describe(self.sp_lat.value(),
                                             self.sp_lon.value())
            self.ed_name.setText(self.auto_name)
            self.ed_name.setCursorPosition(0)

    def _cell_text(self):
        lat = self.sp_lat.value()
        ew = 0.625 * 111.32 * math.cos(math.radians(lat))
        self.lb_cell.setText(tr("pt.cell", num(0.5 * 111.2, 0), num(ew, 0)))

    def _transform(self, to_wgs):
        wgs = QgsCoordinateReferenceSystem("EPSG:4326")
        crs = self.canvas.mapSettings().destinationCrs()
        if not crs.isValid():
            crs = wgs
        a, b = (crs, wgs) if to_wgs else (wgs, crs)
        return QgsCoordinateTransform(a, b, QgsProject.instance())

    # ---- map
    def pick(self):
        if self.tool is None:
            self.tool = PickTool(self.canvas)
            self.tool.canvasClicked.connect(self._picked)
            self.tool.escaped.connect(self._back)
        self.old_tool = self.canvas.mapTool()
        self.canvas.setMapTool(self.tool)
        self.dlg.hide()
        self.canvas.setFocus()
        self.iface.messageBar().pushMessage(
            "Clima-o-rama", tr("pt.pick.msg"), duration=6)

    def _picked(self, point, _button=None):
        try:
            p = self._transform(to_wgs=True).transform(point)
            if abs(p.y()) <= 90 and math.isfinite(p.x()):
                self.sp_lat.setValue(p.y())
                self.sp_lon.setValue(wrap_lon(p.x()))
                self.show_marks(False)
                self.ask_elevation()
        except Exception as e:  # outside the area of the project CRS
            self.bar.msg(tr("pt.error", e))
        self._back()

    def _back(self):
        self._restore_tool()
        self.dlg.show()
        self.dlg.raise_()
        self.dlg.activateWindow()

    def _restore_tool(self):
        if self.tool is not None and self.canvas.mapTool() is self.tool:
            if self.old_tool is not None and self.old_tool is not self.tool:
                self.canvas.setMapTool(self.old_tool)
            else:
                self.canvas.unsetMapTool(self.tool)

    def show_marks(self, zoom):
        self.clear_marks()
        lat, lon = self.sp_lat.value(), self.sp_lon.value()
        ct = self._transform(to_wgs=False)
        try:
            west, south, east, north = cell_of(lat, lon)
            geom = QgsGeometry.fromRect(QgsRectangle(west, south, east,
                                                     north))
            geom = geom.densifyByCount(10)
            geom.transform(ct)
            pt = ct.transform(QgsPointXY(lon, lat))
        except Exception as e:  # the cell does not fit in the project CRS
            self.bar.msg(tr("pt.error", e))
            return
        self.band = QgsRubberBand(self.canvas, _polygon_type())
        self.band.setColor(QColor(198, 40, 40, 200))
        self.band.setFillColor(QColor(198, 40, 40, 30))
        self.band.setWidth(2)
        self.band.setToGeometry(geom, None)
        self.mark = QgsVertexMarker(self.canvas)
        self.mark.setCenter(pt)
        self.mark.setColor(QColor("#c62828"))
        self.mark.setPenWidth(3)
        self.mark.setIconSize(14)
        if zoom:
            box = geom.boundingBox()
            box.scale(1.6)
            self.canvas.setExtent(box)
            self.canvas.refresh()

    def clear_marks(self):
        for item in (self.band, self.mark):
            if item is not None:
                self.canvas.scene().removeItem(item)
        self.band = self.mark = None

    def read_dem(self):
        lay = self.cb_dem.currentLayer()
        if lay is None:
            return
        ct = QgsCoordinateTransform(QgsCoordinateReferenceSystem("EPSG:4326"),
                                    lay.crs(), QgsProject.instance())
        try:
            z, ok = lay.dataProvider().sample(ct.transform(
                QgsPointXY(self.sp_lon.value(), self.sp_lat.value())), 1)
        except Exception:
            ok = False
        if ok and math.isfinite(z):
            self.sp_z.setValue(z)
        else:
            self.bar.msg(tr("pt.dem.no"))

    # ---- download
    def run(self):
        self._next_name()  # the coordinates may have just changed
        name = self.ed_name.text().strip()
        if not name:
            go_to(self.sec, 0, self.ed_name)
            return
        # what was asked belongs to this moment, not to the end of the
        # download
        self._start(name, self.sp_lat.value(), self.sp_lon.value(),
                    self.sp_z.value() if self.chk_man.isChecked() else None,
                    self.sp_lapse.value() if self.chk_alt.isChecked()
                    else None, None)

    def run_example(self):
        """One of the climates of the world: never corrected, and the type
        it should have is kept to compare."""
        code = self.cb_world.currentData()
        name, lat, lon, _ = world.example(code)
        if self.task is not None:
            return
        self.sp_lat.setValue(lat)
        self.sp_lon.setValue(lon)
        self.show_marks(True)
        self._start(name, lat, lon, None, None, code)

    def _start(self, name, lat, lon, z, lapse, expected):
        if self.task is not None:
            return
        y0, y1 = self.sp_y0.value(), self.sp_y1.value()
        if y1 < y0:
            go_to(self.sec, 1, self.sp_y1)
            self.bar.msg(tr("pt.err.period"))
            return
        self.timer.stop()  # the download brings the elevation too
        self.lapse, self.expected = lapse, expected
        self.manual = z is not None
        self.key = (cell_of(lat, lon), y0, y1)
        site = None
        if self.key in self.cache:
            self.bar.msg(tr("pt.cached"))
            site = copy.copy(self.cache[self.key])
            site.name, site.lat, site.lon = name, lat, lon
        else:
            self.bar.msg(tr("pt.getting", name, y0, y1))
        self.bar.busy(True)
        self.btn_world.setEnabled(False)
        self.bar.progress.setRange(0, 0)
        self.task = FetchTask(name, lat, lon, y0, y1, site, z)
        self.task.taskCompleted.connect(self._done)
        self.task.taskTerminated.connect(self._failed)
        QgsApplication.taskManager().addTask(self.task)

    def cancel(self):
        if self.task is not None:
            self.task.cancel()

    def _idle(self):
        self.task = None
        self.btn_world.setEnabled(True)
        self.bar.progress.setRange(0, 100)
        self.bar.busy(False)

    def _done(self):
        site, z = self.task.site, self.task.z
        self._idle()
        self.cache.setdefault(self.key, copy.copy(site))
        site.z_site, site.lapse = z, self.lapse
        site.expected = self.expected
        if not self.manual and (site.lat, site.lon) == (
                self.sp_lat.value(), self.sp_lon.value()):
            self._set_z(z)
        self._ready(site)

    def _failed(self):
        err = self.task.error
        self._idle()
        self.bar.msg(tr("pt.error", err) if err else tr("cancelled"))
        if self.z_state == "wait":
            self.ask_elevation()

    def _ready(self, site):
        if site.lapse is not None and not site.corrected:
            self.bar.msg(tr("pt.noz"))
        res = self.dlg.result(site)
        self.bar.msg(tr("pt.done", site.name, num(site.t_mean),
                        num(site.p_year, 0), world.full(res["kg"])))
        span = site.y1 - site.y0 + 1
        if span < 30:
            self.bar.msg(tr("pt.years", span))
        if min(site.years) < span:
            self.bar.msg(tr("pt.gaps", min(site.years), span))
        self.dlg.add_site(site)
        # a typed name was for this place: the next one gets its own
        if self.ed_name.text().strip() == site.name:
            self.auto_name = site.name

    def cleanup(self):
        self.timer.stop()
        self.cancel()
        for t in (self.task, self.z_task):  # no answers to a dead window
            if t is not None:
                t.taskCompleted.disconnect()
                t.taskTerminated.disconnect()
                t.cancel()
        self.task = self.z_task = None
        self._restore_tool()
        self.clear_marks()
