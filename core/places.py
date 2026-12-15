"""Name of a point from the nearest town, without internet.

data/places.txt comes from GeoNames (CC BY 4.0): places over 5,000
inhabitants, without neighbourhoods.
"""

import math
import os

from .i18n import lang, num, tr

PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data",
                    "places.txt")
INSIDE = 5.0    # km: the point is in the town
CLOSE = 50.0    # km: up to here, "near"
FAR = 500.0     # km: beyond, only coordinates
_rows = []      # (lat, lon, thousands, name, Spanish name, country)
_countries = {}


def _load():
    with open(PATH, encoding="utf-8") as fh:
        code = None
        for line in fh:
            if line[0] == "#":
                continue
            f = line.rstrip("\n").split("\t")
            if line[0] == ">":
                code = f[0][1:]
                _countries[code] = (f[1], f[2])
            else:
                _rows.append((float(f[0]), float(f[1]), int(f[2]), f[3],
                              f[4] if len(f) > 4 else f[3], code))


def distance(la0, lo0, la1, lo1):
    """Great circle, km."""
    a, b = math.radians(la0), math.radians(la1)
    h = (math.sin((b - a) / 2) ** 2 + math.cos(a) * math.cos(b)
         * math.sin(math.radians(lo1 - lo0) / 2) ** 2)
    return 12742.0 * math.asin(min(1.0, math.sqrt(h)))


def nearest(lat, lon):
    """(row, km) or None. Inside several towns, the one whose centre is
    closest for its size: near Madrid's outskirts it is still Madrid."""
    if not _rows:
        _load()
    band = FAR / 111.0
    best = inside = None
    for row in _rows:
        if abs(row[0] - lat) > band:
            continue
        d = distance(lat, lon, row[0], row[1])
        if best is None or d < best[1]:
            best = (row, d)
            band = min(band, max(d, CLOSE) / 110.0)
        # radius of a round town with 5,000 inhabitants per km2
        size = math.sqrt(row[2] / (5.0 * math.pi))
        if d <= max(INSIDE, size):
            score = d / max(1.0, size)
            if inside is None or score < inside[2]:
                inside = (row, d, score)
    if inside:
        return inside[0], 0.0
    return best if best and best[1] <= FAR else None


def coordinates(lat, lon):
    west = "O" if lang() == "es" else "W"
    return "%s° %s, %s° %s" % (
        num(abs(lat), 2), "N" if lat >= 0 else "S",
        num(abs(lon), 2), "E" if lon >= 0 else west)


def describe(lat, lon):
    """'Cieza, España', 'Cerca de Cieza, España', 'A 180 km de ...' or the
    coordinates, in the current language."""
    hit = nearest(lat, lon)
    if hit is None:
        return coordinates(lat, lon)
    row, d = hit
    es = lang() == "es"
    town = row[4] if es else row[3]
    country = _countries[row[5]][0 if es else 1]
    text = town if town == country else "%s, %s" % (town, country)
    if d == 0:
        return text
    if d <= CLOSE:
        return tr("pl.near", text)
    return tr("pl.far", int(round(d, -1)), text)
