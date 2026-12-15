"""Monthly normals of one place. Pure Python, no QGIS."""

import calendar

LAPSE = 6.5  # degrees C per km


class Site:
    """One place with its twelve monthly normals (January first)."""

    def __init__(self, name, lat, lon, y0, y1, t, p, years, z_cell=None,
                 version=""):
        self.name, self.lat, self.lon = name, lat, lon
        self.y0, self.y1 = y0, y1
        self.t_raw = list(t)     # degrees C, as downloaded
        self.p = list(p)         # mm per month
        self.years = list(years)  # complete years behind each month
        self.z_cell = z_cell     # mean elevation of the grid cell (m)
        self.z_site = None       # elevation of the place (m)
        self.expected = None     # type of a "climates of the world" example
        self.lapse = None        # degrees C per km, None = no correction
        self.version = version

    @property
    def shift(self):
        if not self.corrected:
            return 0.0
        return -(self.z_site - self.z_cell) / 1000.0 * self.lapse

    @property
    def corrected(self):
        return not (self.lapse is None or self.z_site is None
                    or self.z_cell is None)

    @property
    def t(self):
        s = self.shift
        return [v + s for v in self.t_raw]

    @property
    def t_mean(self):
        return sum(self.t) / 12.0

    @property
    def p_year(self):
        return sum(self.p)

    @property
    def t_range(self):
        return max(self.t) - min(self.t)

    @property
    def z_gap(self):
        """Metres between the place and the mean of its cell, or None."""
        if self.z_site is None or self.z_cell is None:
            return None
        return self.z_site - self.z_cell

    def dry(self):
        """Gaussen: a month is dry when P < 2T."""
        return [p < 2 * t for t, p in zip(self.t, self.p)]

    def cell(self):
        return cell_of(self.lat, self.lon)


def wrap_lon(lon):
    return (lon + 180.0) % 360.0 - 180.0


def cell_of(lat, lon):
    """(west, south, east, north) of the MERRA-2 cell (0.625 x 0.5 degrees,
    centres at multiples of those steps counted from -180 and -90)."""
    lon = wrap_lon(lon)
    cx = -180.0 + round((lon + 180.0) / 0.625) * 0.625
    cy = -90.0 + round((lat + 90.0) / 0.5) * 0.5
    return (cx - 0.3125, max(-90.0, cy - 0.25),
            cx + 0.3125, min(90.0, cy + 0.25))


def normals(temp, rain, y0, y1, rain_is_rate):
    """Monthly means from {(year, month): value}; missing values are absent.

    rain_is_rate: True for mm/day (times the days of each month), False for
    mm per month. Returns (t[12], p[12], years[12]); years counts the years
    with both variables."""
    t, p, n = [], [], []
    for m in range(1, 13):
        ys = [y for y in range(y0, y1 + 1)
              if (y, m) in temp and (y, m) in rain]
        n.append(len(ys))
        if not ys:
            t.append(None)
            p.append(None)
            continue
        t.append(sum(temp[y, m] for y in ys) / len(ys))
        p.append(sum(rain[y, m] * (calendar.monthrange(y, m)[1]
                                   if rain_is_rate else 1)
                     for y in ys) / len(ys))
    return t, p, n
