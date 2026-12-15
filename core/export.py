"""Files: PNG, SVG, PDF sheet, Excel, CSV, and the point layer / GeoPackage."""

import csv
import html
import os
import re

from qgis.core import (QgsCategorizedSymbolRenderer,
                       QgsCoordinateTransformContext, QgsFeature, QgsGeometry,
                       QgsMarkerSymbol, QgsPointXY, QgsRendererCategory,
                       QgsVectorFileWriter, QgsVectorLayer)
from qgis.PyQt.QtCore import QBuffer, QIODevice, QMarginsF, QRectF, QSize
from qgis.PyQt.QtGui import (QColor, QImage, QPageLayout, QPageSize, QPainter,
                             QPdfWriter, QTextDocument)
from qgis.PyQt.QtSvg import QSvgGenerator

from ..gui import chart
from . import world, xlsx
from .i18n import lang, months, num, step, tr

PLUGIN_DIR = os.path.dirname(os.path.dirname(__file__))
GAP = 300  # metres between place and cell that deserve a warning


def slug(name):
    s = re.sub(r"[^\w\-]+", "_", name, flags=re.UNICODE).strip("_")
    return s[:60] or "sitio"


def unique_stems(sites):
    """File name of each place; repeated names get a number."""
    out, seen = [], set()
    for s in sites:
        base = "%s_%d-%d" % (slug(s.name), s.y0, s.y1)
        stem, n = base, 2
        while stem.lower() in seen:
            stem, n = "%s_%d" % (base, n), n + 1
        seen.add(stem.lower())
        out.append(stem)
    return out


def picture(site, res, wl, width=2400):
    k = width / chart.W  # 2400 pixels: 8 inches at 300 dpi
    img = QImage(int(chart.W * k), int(chart.H * k),
                 QImage.Format.Format_RGB32)
    img.setDotsPerMeterX(11811)
    img.setDotsPerMeterY(11811)
    img.fill(QColor("#ffffff"))
    qp = QPainter(img)
    chart.draw(qp, QRectF(0, 0, img.width(), img.height()), site, res, wl)
    qp.end()
    return img


def png(path, site, res, wl):
    if not picture(site, res, wl).save(path):
        raise OSError(tr("ex.err.write", path))


def excel(path, sites, results, wl):
    figures = []
    for s, r in zip(sites, results):
        buf = QBuffer()
        buf.open(QIODevice.OpenModeFlag.WriteOnly)
        picture(s, r, wl, 1600).save(buf, "PNG")
        figures.append(bytes(buf.data()))
    try:
        xlsx.write(path, sites, results, figures)
    except PermissionError:
        raise OSError(tr("ex.err.open", path))


def svg(path, site, res, wl):
    g = QSvgGenerator()
    g.setFileName(path)
    g.setSize(QSize(int(chart.W), int(chart.H)))
    g.setViewBox(QRectF(0, 0, chart.W, chart.H))
    g.setTitle(site.name)
    qp = QPainter()
    if not qp.begin(g):
        raise OSError(tr("ex.err.write", path))
    chart.draw(qp, QRectF(0, 0, chart.W, chart.H), site, res, wl)
    qp.end()


def _block(title, code, steps):
    return "<p><b>%s: %s</b></p><ol>%s</ol>" % (
        html.escape(title), html.escape(code),
        "".join("<li>%s</li>" % html.escape(step(k, a), quote=False)
                for k, a in steps))


def notes_of(res, site):
    """Warnings about the type, as plain sentences."""
    notes = [(tr("cl.weak", ", ".join(world.full(c) if len(res["other"]) < 3
                                      else c for c in res["other"]))
              if res["other"] else tr("cl.firm")) + " "
             + tr("cl.weaknote")]
    if site.z_gap is not None and abs(site.z_gap) >= GAP:
        notes.append(tr("cl.zgap", num(site.z_site, 0), num(site.z_cell, 0)))
    if site.expected:
        notes.append(tr("cl.exp.ok", site.expected)
                     if site.expected == res["kg"]
                     else tr("cl.exp.no", site.expected, res["kg"]))
    return notes


def steps_html(res, site):
    """Köppen-Geiger explained, shared by tab 2 and the PDF."""
    return _block(tr("cl.kg"), world.full(res["kg"]), res["kg_steps"]) + \
        "".join("<p>%s</p>" % html.escape(n) for n in notes_of(res, site))


def table_html(site):
    def row(head, vals, last):
        return "<tr><td><b>%s</b></td>%s<td align='center'><b>%s</b></td>" \
            "</tr>" % (head, "".join("<td align='center'>%s</td>" % v
                                     for v in vals), last)
    dry = site.dry()
    return ("<table border='1' cellspacing='0' cellpadding='3' "
            "width='100%%'>%s%s%s%s</table>" % (
                row(tr("tb.month"), ["<b>%s</b>" % m for m in months()],
                    tr("tb.year")),
                row("T (°C)", [num(v) for v in site.t], num(site.t_mean)),
                row("P (mm)", [num(v, 0) for v in site.p],
                    num(site.p_year, 0)),
                row(tr("tb.dry"), ["×" if d else "" for d in dry],
                    str(sum(dry)))))


def pdf(path, site, res, wl):
    w = QPdfWriter(path)
    w.setResolution(300)
    w.setTitle("Clima-o-rama: %s" % site.name)
    w.setPageLayout(QPageLayout(QPageSize(QPageSize.PageSizeId.A4),
                                QPageLayout.Orientation.Portrait,
                                QMarginsF(0, 0, 0, 0)))
    qp = QPainter()
    if not qp.begin(w):
        raise OSError(tr("ex.err.write", path))
    qp.scale(300 / 72.0, 300 / 72.0)  # from here on, points: 595 x 842
    left, width = 45.0, 505.0
    xx = left
    for name in ("uat.png", "fic.png"):
        img = QImage(os.path.join(PLUGIN_DIR, "logos", name))
        if not img.isNull():
            lw = 34.0 * img.width() / img.height()
            qp.drawImage(QRectF(xx, 28, lw, 34), img)
            xx += lw + 14
    logo = QImage(os.path.join(PLUGIN_DIR, "art", "logo.png"))
    if not logo.isNull():
        lw = 46.0 * logo.width() / logo.height()
        qp.drawImage(QRectF(left + width - lw, 22, lw, 46), logo)
    ch = width * chart.H / chart.W
    chart.draw(qp, QRectF(left, 74, width, ch), site, res, wl)
    doc = QTextDocument()
    doc.setDocumentMargin(0)
    doc.setDefaultStyleSheet(
        "body, p, li, td { color: #000000; } p, li { text-align: justify; }"
        "p { margin: 4px 0 2px 0; } ol { margin: 0 0 2px 0; }")
    body = table_html(site) + steps_html(res, site)
    top = 74 + ch + 8
    room = 842 - 30 - top
    size = 10.0
    while True:  # explanations are of variable length: one page always
        f = chart._font(10)
        f.setPixelSize(int(round(size * 10)))
        doc.setDefaultFont(f)
        doc.setDefaultStyleSheet(
            "p, li, td { color: #000000; } li, p { text-align: justify; }"
            "p { margin-top: 30px; margin-bottom: 15px; }"
            "ol { margin-top: 0px; margin-bottom: 10px; }")
        doc.setIndentWidth(180)
        doc.setHtml("<body>%s</body>" % body)
        doc.setTextWidth(width * 10)
        if doc.size().height() / 10 <= room or size <= 7:
            break
        size -= 0.25
    qp.save()
    qp.translate(left, top)
    qp.scale(0.1, 0.1)  # ten times larger layout: no rounding of letters
    doc.drawContents(qp)
    qp.restore()
    qp.end()


def csv_file(path, sites):
    es = lang() == "es"

    def f(v, nd):
        s = "" if v is None else "%.*f" % (nd, v)
        return s.replace(".", ",") if es else s

    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.writer(fh, delimiter=";" if es else ",")
        wr.writerow(["site", "lat", "lon", "start", "end", "month",
                     "t_c", "t_uncorrected_c", "p_mm", "dry", "years"])
        for s in sites:
            for i in range(12):
                wr.writerow([s.name, f(s.lat, 5), f(s.lon, 5), s.y0, s.y1,
                             i + 1, f(s.t[i], 2), f(s.t_raw[i], 2),
                             f(s.p[i], 1), int(s.dry()[i]), s.years[i]])


def layer(sites, results):
    """Memory layer (EPSG:4326) with the climate of each place."""
    num_f = ["z_cell", "z_site", "t_mean", "t_cold", "t_warm", "t_shift",
             "p_year"] + ["t%02d" % m for m in range(1, 13)] + [
                 "p%02d" % m for m in range(1, 13)]
    uri = ("Point?crs=EPSG:4326&field=name:string(100)&field=start:integer"
           "&field=end:integer&field=dry_months:integer"
           "&field=koppen:string(10)&field=koppen_name:string(80)"
           + "".join("&field=%s:double" % n for n in num_f))
    vl = QgsVectorLayer(uri, tr("ex.layername"), "memory")
    feats = []
    for s, r in zip(sites, results):
        ft = QgsFeature(vl.fields())
        ft.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(s.lon, s.lat)))
        ft.setAttributes(
            [s.name, s.y0, s.y1, sum(s.dry()), r["kg"],
             world.name(r["kg"]), s.z_cell, s.z_site, round(s.t_mean, 2),
             round(min(s.t), 2), round(max(s.t), 2), round(s.shift, 2),
             round(s.p_year, 1)] + [round(v, 2) for v in s.t]
            + [round(v, 1) for v in s.p])
        feats.append(ft)
    vl.dataProvider().addFeatures(feats)
    vl.updateExtents()
    paint(vl, {r["kg"] for r in results})
    return vl


def paint(vl, codes):
    """Each type with the colour of the published world maps."""
    cats = []
    for code in world.TYPES:  # in the usual order, not alphabetical
        if code in codes:
            sym = QgsMarkerSymbol.createSimple({
                "name": "circle", "size": "4.5", "color": world.colour(code),
                "outline_color": "#202020", "outline_width": "0.3"})
            cats.append(QgsRendererCategory(code, sym, world.full(code)))
    vl.setRenderer(QgsCategorizedSymbolRenderer("koppen", cats))


def gpkg(path, sites, results):
    opt = QgsVectorFileWriter.SaveVectorOptions()
    opt.driverName = "GPKG"
    opt.layerName = "clima_o_rama"
    out = QgsVectorFileWriter.writeAsVectorFormatV3(
        layer(sites, results), path, QgsCoordinateTransformContext(), opt)
    if out[0] != QgsVectorFileWriter.WriterError.NoError:
        raise OSError("%s (%s)" % (tr("ex.err.write", path), out[1]))
    # keep the colours inside the file, as its default style
    vl = QgsVectorLayer(path + "|layername=clima_o_rama", "c", "ogr")
    if vl.isValid():
        paint(vl, {r["kg"] for r in results})
        vl.saveStyleToDatabase("clima_o_rama", "", True, "")
