"""The climograph, drawn with QPainter (no matplotlib): the same code paints
the window, the PNG, the SVG and the PDF.

Both axes follow Gaussen: 1 degree C on the left is 2 mm on the right. In the
Walter-Lieth style the scale is ten times shorter above 100 mm.
"""

import math

from qgis.PyQt.QtCore import QPointF, QRectF, QSize, Qt
from qgis.PyQt.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPolygonF
from qgis.PyQt.QtWidgets import QSizePolicy, QWidget

from ..core import world
from ..core.i18n import lang, months, num, tr

BLACK = QColor("#000000")
GRID = QColor("#d9d9d9")
BLUE = QColor("#3b82c4")
DARK = QColor("#1f4e8c")
RED = QColor("#c62828")
DRY = QColor("#fbe3b5")
AL = Qt.AlignmentFlag
W, H = 760.0, 520.0  # drawing units; everything is scaled to the target


def u_rain(mm, wl):
    """Rain in units of the temperature axis."""
    if wl and mm > 100:
        return 50 + (mm - 100) / 20.0
    return mm / 2.0


def limits(sites, wl):
    """(low, high) of the temperature axis for a set of places."""
    hi = max(max(max(s.t), max(u_rain(p, wl) for p in s.p)) for s in sites)
    lo = min(0.0, min(min(s.t) for s in sites))
    step = _step(hi - lo)
    return (math.floor(lo / step) * step,
            max(step, math.ceil((hi + 0.01) / step) * step))


def _step(span):
    for s in (5, 10, 20, 25, 50, 100, 200):
        if span / s <= 8:
            return s
    return 500


def _font(px, bold=False, italic=False):
    f = QFont("Sans Serif")
    f.setStyleHint(QFont.StyleHint.SansSerif)
    f.setPixelSize(px)
    f.setBold(bold)
    f.setItalic(italic)
    return f


def draw(qp, target, site, res, wl=False, lim=None):
    """Paint the climograph of a site inside the rectangle target."""
    qp.save()
    k = min(target.width() / W, target.height() / H)
    qp.translate(target.x() + (target.width() - W * k) / 2,
                 target.y() + (target.height() - H * k) / 2)
    qp.scale(k, k)
    qp.setRenderHint(QPainter.RenderHint.Antialiasing)
    qp.fillRect(QRectF(0, 0, W, H), QColor("#ffffff"))

    t, p, dry = site.t, site.p, site.dry()
    names, order = months(), list(range(12))
    if site.lat < 0 and wl:  # Walter: the warm season in the middle
        order = order[6:] + order[:6]
    t, p = [t[i] for i in order], [p[i] for i in order]
    dry, names = [dry[i] for i in order], [names[i] for i in order]

    _header(qp, site, res, [n for n, d in zip(names, dry) if d])
    lo, hi = lim or limits([site], wl)
    box = QRectF(62, 112, W - 124, 318)
    cw = box.width() / 12.0

    def y(v):
        return box.bottom() - (v - lo) / (hi - lo) * box.height()

    def x(i):
        return box.left() + (i + 0.5) * cw

    if not wl:
        for i, d in enumerate(dry):
            if d:
                qp.fillRect(QRectF(box.left() + i * cw, box.top(), cw,
                                   box.height()), DRY)
    _axes(qp, box, y, lo, hi, wl)
    if wl:
        _areas(qp, box, y, t, p, lo)
    else:
        qp.setPen(QPen(DARK, 1))
        qp.setBrush(QBrush(BLUE))
        for i, v in enumerate(p):
            top = y(v / 2.0)
            qp.drawRect(QRectF(x(i) - cw * 0.31, top, cw * 0.62,
                               y(0) - top))
    qp.setBrush(Qt.BrushStyle.NoBrush)
    qp.setPen(QPen(BLACK, 1))
    qp.drawLine(QPointF(box.left(), y(0)), QPointF(box.right(), y(0)))
    if not wl:
        qp.setPen(QPen(RED, 2.6))
        qp.drawPolyline(QPolygonF([QPointF(x(i), y(v))
                                   for i, v in enumerate(t)]))
        qp.setBrush(QBrush(RED))
        for i, v in enumerate(t):
            qp.drawEllipse(QPointF(x(i), y(v)), 3.4, 3.4)
    qp.setPen(BLACK)
    for i, n in enumerate(names):
        qp.setFont(_font(14, bold=dry[i]))
        qp.drawText(QRectF(x(i) - cw / 2, box.bottom() + 4, cw, 20),
                    AL.AlignCenter, n)
    _legend(qp, wl)
    _footer(qp, site)
    qp.restore()


def _header(qp, site, res, dry_names):
    qp.setPen(BLACK)
    size = 20
    title = tr("ch.head", site.name, site.y0, site.y1)
    qp.setFont(_font(size, True))
    while size > 11 and qp.fontMetrics().horizontalAdvance(title) > W - 30:
        size -= 1
        qp.setFont(_font(size, True))
    qp.drawText(QRectF(15, 8, W - 30, 26), AL.AlignCenter, title)
    qp.setFont(_font(13))
    qp.drawText(QRectF(15, 35, W - 30, 18), AL.AlignCenter, tr(
        "ch.sum", num(site.t_mean), num(site.p_year, 0),
        ("%d (%s)" % (len(dry_names), " ".join(dry_names)))
        if dry_names else tr("ch.none")))
    qp.setFont(_font(14, True))
    qp.drawText(QRectF(15, 55, W - 30, 20), AL.AlignCenter,
                "Köppen-Geiger: " + world.full(res["kg"]))


def _axes(qp, box, y, lo, hi, wl):
    step = _step(hi - lo)
    qp.setFont(_font(12))
    v = lo
    while v <= hi + 1e-6:
        qp.setPen(QPen(GRID, 1))
        qp.drawLine(QPointF(box.left(), y(v)), QPointF(box.right(), y(v)))
        qp.setPen(BLACK)
        # with a shortened rain axis the temperature scale stops at 50
        if not wl or v <= 50:
            qp.drawText(QRectF(box.left() - 46, y(v) - 9, 40, 18),
                        AL.AlignRight | AL.AlignVCenter, num(v, 0))
        if v >= 0:
            mm = 100 + (v - 50) * 20 if wl and v > 50 else 2 * v
            qp.drawText(QRectF(box.right() + 6, y(v) - 9, 46, 18),
                        AL.AlignLeft | AL.AlignVCenter, num(mm, 0))
        v += step
    if wl and hi > 50:
        qp.setPen(QPen(DARK, 1, Qt.PenStyle.DashLine))
        qp.drawLine(QPointF(box.left(), y(50)), QPointF(box.right(), y(50)))
    qp.setPen(QPen(BLACK, 1))
    qp.drawLine(box.topLeft(), box.bottomLeft())
    qp.drawLine(box.topRight(), box.bottomRight())
    qp.drawText(QRectF(8, box.top() - 25, 200, 18),
                AL.AlignLeft | AL.AlignVCenter, tr("ch.temp"))
    qp.drawText(QRectF(W - 208, box.top() - 25, 200, 18),
                AL.AlignRight | AL.AlignVCenter, tr("ch.rain"))


def _areas(qp, box, y, t, p, lo):
    """Walter-Lieth: dotted dry period, hatched humid period, solid blue
    above 100 mm. The year is closed: December meets January."""
    cw = box.width() / 12.0

    def at(s, pos):
        i = math.floor(pos)
        f = pos - i
        return s[i % 12] * (1 - f) + s[(i + 1) % 12] * f

    # breakpoints: edges, months, T = P/2 crossings and the 100 mm line
    xs = [-0.5] + list(range(12)) + [11.5]
    cuts = set(xs)
    for a, b in zip(xs, xs[1:]):
        for fn in (lambda q: at(t, q) - at(p, q) / 2.0,
                   lambda q: at(p, q) - 100.0):
            # inside one interval both series are straight lines
            va, vb = fn(a), fn(b - 1e-9)
            if va * vb < 0:
                cuts.add(a + (b - a) * va / (va - vb))
    xs = sorted(cuts)

    def px(q):
        return box.left() + (q + 0.5) * cw

    def band(a, b, lower, upper):
        poly = QPolygonF([QPointF(px(a), y(lower(a))),
                          QPointF(px(a), y(upper(a))),
                          QPointF(px(b), y(upper(b))),
                          QPointF(px(b), y(lower(b)))])
        qp.drawPolygon(poly)

    def ft(q):
        return at(t, q)

    def fp(q):
        return u_rain(at(p, q), True)

    qp.setPen(Qt.PenStyle.NoPen)
    for a, b in zip(xs, xs[1:]):
        mid = (a + b) / 2.0
        if ft(mid) > at(p, mid) / 2.0:
            qp.setBrush(QBrush(QColor("#fdf0d5")))
            band(a, b, lambda q: at(p, q) / 2.0, ft)
            _pattern(qp, px(a), px(b), lambda v: y(at(p, v) / 2.0),
                     lambda v: y(ft(v)), box, cw, dots=True)
        else:
            over = at(p, mid) > 100
            qp.setBrush(QBrush(QColor("#e3eef9")))
            band(a, b, ft, (lambda q: max(50.0, ft(q))) if over else fp)
            _pattern(qp, px(a), px(b), lambda v: y(ft(v)),
                     lambda v: y(max(50.0, ft(v)) if over else fp(v)),
                     box, cw, dots=False)
            if over:
                qp.setPen(QPen(BLUE, 0.6))  # no white seams between pieces
                qp.setBrush(QBrush(BLUE))
                band(a, b, lambda q: max(50.0, ft(q)), fp)
        qp.setPen(Qt.PenStyle.NoPen)
    qp.setBrush(Qt.BrushStyle.NoBrush)
    qp.setPen(QPen(DARK, 2.4))
    qp.drawPolyline(QPolygonF([QPointF(px(q), y(fp(q))) for q in xs]))
    qp.setPen(QPen(RED, 2.6))
    qp.drawPolyline(QPolygonF([QPointF(px(q), y(ft(q))) for q in xs]))


def _pattern(qp, x0, x1, f_low, f_high, box, cw, dots):
    """Vertical hatching (humid) or dots (dry) on a regular grid, so that
    it also works in SVG and PDF, where Qt brush patterns do not scale."""
    gap = 6.0
    n = math.ceil((x0 - box.left()) / gap)
    while box.left() + n * gap < x1:
        xx = box.left() + n * gap
        q = (xx - box.left()) / cw - 0.5
        a, b = f_low(q), f_high(q)
        if dots:
            qp.setPen(Qt.PenStyle.NoPen)
            qp.setBrush(QBrush(RED))
            yy = math.ceil(min(a, b) / gap) * gap
            while yy < max(a, b):
                qp.drawEllipse(QPointF(xx, yy), 0.9, 0.9)
                yy += gap
        else:
            qp.setPen(QPen(BLUE, 1.1))
            qp.drawLine(QPointF(xx, a), QPointF(xx, b))
        n += 1


def _legend(qp, wl):
    items = ([(RED, "line", "ch.temp"), (DARK, "line", "ch.rain"),
              (QColor("#fdf0d5"), "box", "ch.dryarea"),
              (QColor("#cfe2f5"), "box", "ch.wetarea"),
              (BLUE, "box", "ch.over")] if wl else
             [(RED, "line", "ch.temp"), (BLUE, "box", "ch.rain"),
              (DRY, "box", "ch.drymonth")])
    qp.setFont(_font(12))
    fm = qp.fontMetrics()
    texts = [tr(k) for _, _, k in items]
    gap = 14
    total = sum(24 + fm.horizontalAdvance(s) for s in texts) + gap * (
        len(items) - 1)
    k = min(1.0, (W - 20) / total)
    qp.save()
    qp.translate((W - total * k) / 2.0, 464)
    qp.scale(k, k)
    xx = 0.0
    for (col, kind, _), s in zip(items, texts):
        if kind == "line":
            qp.setPen(QPen(col, 2.6))
            qp.drawLine(QPointF(xx, 8), QPointF(xx + 18, 8))
        else:
            qp.setPen(QPen(GRID.darker(130), 0.8))
            qp.setBrush(QBrush(col))
            qp.drawRect(QRectF(xx, 2, 18, 12))
        qp.setPen(BLACK)
        w = fm.horizontalAdvance(s)
        qp.drawText(QRectF(xx + 23, -2, w + 4, 20),
                    AL.AlignLeft | AL.AlignVCenter, s)
        xx += 24 + w + gap
    qp.restore()


def place_line(site):
    sep = ", " if lang() == "en" else "; "
    parts = [num(site.lat, 4) + sep + num(site.lon, 4)]
    if site.z_site is not None:
        parts.append(tr("ch.zsite", num(site.z_site, 0)))
    if site.z_cell is not None:
        parts.append(tr("ch.zcell", num(site.z_cell, 0)))
    if site.corrected:
        parts.append(tr("ch.corr", ("+" if site.shift > 0 else "")
                        + num(site.shift), num(site.lapse)))
    else:
        parts.append(tr("ch.nocorr"))
    return "   ·   ".join(parts)


def _footer(qp, site):
    qp.setPen(BLACK)
    qp.setFont(_font(11))
    qp.drawText(QRectF(10, 483, W - 20, 16), AL.AlignCenter,
                place_line(site))
    qp.drawText(QRectF(10, 499, W - 20, 16), AL.AlignCenter, tr("ch.src"))


class ChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.site = self.res = self.lim = None
        self.wl = False
        self.setMinimumSize(300, 220)
        self.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Expanding)

    def sizeHint(self):  # noqa: N802
        return QSize(int(W), int(H))

    def show_site(self, site, res, wl=False, lim=None):
        self.site, self.res, self.wl, self.lim = site, res, wl, lim
        self.update()

    def paintEvent(self, _ev):  # noqa: N802
        qp = QPainter(self)
        qp.fillRect(self.rect(), QColor("#ffffff"))
        if self.site is None:
            qp.setPen(BLACK)
            qp.drawText(QRectF(self.rect()), AL.AlignCenter, tr("ch.empty"))
        else:
            draw(qp, QRectF(self.rect()), self.site, self.res, self.wl,
                 self.lim)
        qp.end()
