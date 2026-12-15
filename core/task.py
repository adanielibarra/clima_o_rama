"""Background downloads (QgsTask) so QGIS stays responsive."""

from qgis.core import Qgis, QgsMessageLog, QgsTask

from . import elevation, power
from .compat import qenum

TAG = "Clima-o-rama"


class _Base(QgsTask):
    def __init__(self, title):
        super().__init__(title, qenum(QgsTask, "Flag", "CanCancel"))
        self.error = None
        self.proxy = elevation.qgis_proxy()  # here: main thread

    def run(self):
        try:
            self.work()
            return not self.isCanceled()
        except Exception as e:  # shown in the tab's log
            import traceback
            QgsMessageLog.logMessage(traceback.format_exc(), TAG,
                                     qenum(Qgis, "MessageLevel", "Warning"))
            self.error = str(e)
            return False


class ElevationTask(_Base):
    def __init__(self, lat, lon):
        super().__init__("Clima-o-rama: Copernicus DEM")
        self.lat, self.lon, self.z = lat, lon, None

    def work(self):
        self.z = elevation.get(self.lat, self.lon, self.proxy)


class FetchTask(_Base):
    """Climate (unless it is already here) and elevation of the place."""

    def __init__(self, name, lat, lon, y0, y1, site=None, z=None):
        super().__init__("Clima-o-rama: NASA POWER")
        self.args = (name, lat, lon, y0, y1)
        self.site, self.z = site, z

    def work(self):
        if self.site is None:
            self.site = power.fetch(*self.args)
        if self.z is None and not self.isCanceled():
            self.z = elevation.get(self.args[1], self.args[2], self.proxy)
