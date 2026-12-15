"""Elevation of a point from the Copernicus DEM GLO-30 (public AWS bucket,
no account), as in CLAUDIA. One read of a 1 x 1 degree Cloud Optimized
GeoTIFF: only a few kilobytes travel.

It is a surface model: over forest or buildings it is some metres above the
ground.
"""

import math

from osgeo import gdal

BASE = ("/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/"
        "Copernicus_DSM_COG_10_%(n)s_00_%(e)s_00_DEM/"
        "Copernicus_DSM_COG_10_%(n)s_00_%(e)s_00_DEM.tif")
OPTIONS = {
    "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
    "GDAL_HTTP_CONNECTTIMEOUT": "10",
    "GDAL_HTTP_TIMEOUT": "25",
}
_cache = {}


def tile(lat, lon):
    la, lo = math.floor(min(lat, 89.99999)), math.floor(min(lon, 179.99999))
    return BASE % {"n": ("N%02d" if la >= 0 else "S%02d") % abs(la),
                   "e": ("E%03d" if lo >= 0 else "W%03d") % abs(lo)}


def qgis_proxy():
    """(url, user:password) of the proxy set in QGIS, or ("", ""). Call it
    from the main thread."""
    from qgis.core import QgsNetworkAccessManager
    from qgis.PyQt.QtNetwork import QNetworkProxy
    px = QgsNetworkAccessManager.instance().fallbackProxy()
    kinds = {QNetworkProxy.ProxyType.HttpProxy: "http",
             QNetworkProxy.ProxyType.HttpCachingProxy: "http",
             QNetworkProxy.ProxyType.Socks5Proxy: "socks5h"}
    if px.type() not in kinds or not px.hostName():
        return "", ""
    return ("%s://%s:%d" % (kinds[px.type()], px.hostName(), px.port()),
            "%s:%s" % (px.user(), px.password()) if px.user() else "")


def get(lat, lon, proxy=("", "")):
    """Metres, or None: open sea (no tile) or no connection. Failures are
    not remembered, so the next try asks again."""
    key = (round(lat, 5), round(lon, 5))
    if key in _cache:
        return _cache[key]
    opts = dict(OPTIONS)
    if proxy[0]:
        opts["GDAL_HTTP_PROXY"] = proxy[0]
        if proxy[1]:
            opts["GDAL_HTTP_PROXYUSERPWD"] = proxy[1]
    old = {k: gdal.GetThreadLocalConfigOption(k) for k in opts}
    for k, v in opts.items():
        gdal.SetThreadLocalConfigOption(k, v)
    gdal.PushErrorHandler("CPLQuietErrorHandler")
    try:
        ds = gdal.Open(tile(lat, lon))
        if ds is None:
            return None
        gt = ds.GetGeoTransform()
        x = int((lon - gt[0]) / gt[1])
        y = int((lat - gt[3]) / gt[5])
        x = max(0, min(ds.RasterXSize - 1, x))
        y = max(0, min(ds.RasterYSize - 1, y))
        arr = ds.GetRasterBand(1).ReadAsArray(x, y, 1, 1)
        z = None if arr is None else float(arr[0][0])
    except RuntimeError:  # GDAL with exceptions on
        return None
    finally:
        gdal.PopErrorHandler()
        for k, v in old.items():
            gdal.SetThreadLocalConfigOption(k, v)
    if z is None or not math.isfinite(z) or z < -500:
        return None
    _cache[key] = z
    return z
