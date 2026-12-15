"""NASA POWER monthly API for one point (no key needed).

https://power.larc.nasa.gov/docs/services/api/temporal/monthly/
"""

import json
from urllib.parse import urlencode

from .climate import Site, normals, wrap_lon
from .compat import qenum
from .i18n import tr

ENDPOINT = "https://power.larc.nasa.gov/api/temporal/monthly/point"
FIRST_YEAR = 1981
MIN_YEARS = 10


class PowerError(Exception):
    pass


def url(lat, lon, y0, y1):
    return ENDPOINT + "?" + urlencode({
        "parameters": "T2M,PRECTOTCORR", "community": "AG",
        "longitude": "%.4f" % wrap_lon(lon), "latitude": "%.4f" % lat,
        "start": y0, "end": y1, "format": "JSON"}, safe=",")


def qgis_get_json(link):
    """GET through the QGIS network stack (it uses the QGIS proxy)."""
    from qgis.core import QgsBlockingNetworkRequest
    from qgis.PyQt.QtCore import QUrl
    from qgis.PyQt.QtNetwork import QNetworkRequest

    blocking = QgsBlockingNetworkRequest()
    err = blocking.get(QNetworkRequest(QUrl(link)))
    content = bytes(blocking.reply().content())
    if err != qenum(QgsBlockingNetworkRequest, "ErrorCode", "NoError"):
        raise PowerError(tr("pw.net", "%s %s" % (
            blocking.errorMessage(), _detail(content))))
    try:
        return json.loads(content.decode("utf-8"))
    except ValueError:
        raise PowerError(tr("pw.json"))


def _detail(content):
    """The reason the API gives in the body of an error, if any."""
    try:
        d = json.loads(content.decode("utf-8"))
        return " ".join(str(m) for m in d.get("messages", []))[:300]
    except (ValueError, AttributeError):
        return ""


def _series(d, key, fill):
    try:
        raw = d["properties"]["parameter"][key]
    except (KeyError, TypeError):
        raise PowerError(tr("pw.missing", key))
    out = {}
    for k, v in raw.items():
        # keys are YYYYMM; month 13 is the annual value
        if len(k) != 6 or not k.isdigit() or not 1 <= int(k[4:]) <= 12:
            continue
        if v is None or abs(float(v) - fill) < 1e-6 or float(v) <= -900:
            continue
        out[int(k[:4]), int(k[4:])] = float(v)
    return out


def parse(d, name, lat, lon, y0, y1):
    fill = float((d.get("header") or {}).get("fill_value", -999))
    temp = _series(d, "T2M", fill)
    rain = _series(d, "PRECTOTCORR", fill)
    units = str(((d.get("parameters") or {}).get("PRECTOTCORR") or {})
                .get("units", "")).lower().replace(" ", "")
    if "day" in units:
        rate = True
    elif units in ("mm", "mm/month"):
        rate = False
    else:  # never guess the units: the total would be 30 times wrong
        raise PowerError(tr("pw.units", units or "?"))
    t, p, n = normals(temp, rain, y0, y1, rate)
    if min(n) < min(MIN_YEARS, y1 - y0 + 1):
        raise PowerError(tr("pw.few", min(n)))
    z = None
    coords = (d.get("geometry") or {}).get("coordinates") or []
    if len(coords) > 2 and coords[2] is not None and coords[2] > -900:
        z = float(coords[2])
    api = (d.get("header") or {}).get("api") or {}
    return Site(name, lat, lon, y0, y1, t, p, n, z,
                str(api.get("version", "")))


def fetch(name, lat, lon, y0, y1, get_json=qgis_get_json):
    return parse(get_json(url(lat, lon, y0, y1)), name, lat, lon, y0, y1)
