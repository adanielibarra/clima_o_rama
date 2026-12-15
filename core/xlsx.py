"""The data as an Excel workbook with the climograph inside, written by
hand (an .xlsx is a zip of XML files): no extra Python packages.

A first sheet with all the places and then one sheet per place: table with
live formulas, figure, facts of the place and the type explained.
"""

import os
import re
import zipfile
from html import escape

from . import world
from .i18n import num, step, tr

PLUGIN_DIR = os.path.dirname(os.path.dirname(__file__))
EMU = 9525  # per pixel at 96 dpi
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
DRAW = "http://schemas.openxmlformats.org/drawingml/2006/"
HEADER, TOTAL, SOFT, DRY = "CFE2F5", "E3EEF9", "F5F8FC", "FBE3B5"


def col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


class Styles:
    """Cell formats, created when first asked for. Text is always black."""

    def __init__(self):
        self.fonts, self.fills, self.xfs = [], [], []
        self.get()
        self._fill("gray125")  # Excel wants these two fills first

    @staticmethod
    def _index(seq, item):
        if item not in seq:
            seq.append(item)
        return seq.index(item)

    def _fill(self, colour):
        if colour is None:
            x = '<fill><patternFill patternType="none"/></fill>'
        elif colour == "gray125":
            x = '<fill><patternFill patternType="gray125"/></fill>'
        else:
            x = ('<fill><patternFill patternType="solid"><fgColor '
                 'rgb="FF%s"/><bgColor indexed="64"/></patternFill></fill>'
                 % colour)
        return self._index(self.fills, x)

    def get(self, size=11, bold=False, fill=None, border=False, fmt=0,
            align="left", wrap=False, top=False):
        font = self._index(self.fonts, (
            '<font>%s<sz val="%s"/><color rgb="FF000000"/><name '
            'val="Calibri"/><family val="2"/></font>'
            % ("<b/>" if bold else "", size)))
        xf = ('<xf numFmtId="%d" fontId="%d" fillId="%d" borderId="%d" '
              'xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" '
              'applyBorder="1" applyAlignment="1"><alignment '
              'horizontal="%s" vertical="%s"%s/></xf>' % (
                  fmt, font, self._fill(fill), 1 if border else 0, align,
                  "top" if top else "center",
                  ' wrapText="1"' if wrap else ""))
        return self._index(self.xfs, xf)

    def xml(self):
        side = "".join('<%s style="thin"><color rgb="FFBFCCDA"/></%s>'
                       % (s, s) for s in ("left", "right", "top", "bottom"))
        return (HEAD + '<styleSheet xmlns="%s">'
                '<numFmts count="2"><numFmt numFmtId="164" '
                'formatCode="0.0"/><numFmt numFmtId="165" '
                'formatCode="0.0000"/></numFmts>'
                '<fonts count="%d">%s</fonts><fills count="%d">%s</fills>'
                '<borders count="2"><border><left/><right/><top/><bottom/>'
                '<diagonal/></border><border>%s<diagonal/></border></borders>'
                '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" '
                'fillId="0" borderId="0"/></cellStyleXfs>'
                '<cellXfs count="%d">%s</cellXfs>'
                '<cellStyles count="1"><cellStyle name="Normal" xfId="0" '
                'builtinId="0"/></cellStyles>'
                '<dxfs count="1"><dxf><fill><patternFill patternType="solid">'
                '<fgColor rgb="FF%s"/><bgColor rgb="FF%s"/></patternFill>'
                '</fill></dxf></dxfs></styleSheet>' % (
                    MAIN, len(self.fonts), "".join(self.fonts),
                    len(self.fills), "".join(self.fills), side,
                    len(self.xfs), "".join(self.xfs), DRY, DRY))


class Sheet:
    def __init__(self, name, widths):
        self.name, self.widths = name, widths
        self.cells, self.heights, self.merges = {}, {}, []
        self.images = []  # (png bytes, column, row, width, height) in px
        self.cond = self.filter = self.freeze = None

    def put(self, r, c, value, style, formula=None):
        self.cells[r, c] = (value, style, formula)

    def span(self, r, c0, c1, value, style):
        for c in range(c0, c1 + 1):
            self.put(r, c, value if c == c0 else None, style)
        self.merges.append("%s%d:%s%d" % (col(c0), r, col(c1), r))

    def _cell(self, r, c):
        v, s, f = self.cells[r, c]
        ref = 'r="%s%d" s="%d"' % (col(c), r, s)
        if f is not None:
            return '<c %s%s><f>%s</f><v>%s</v></c>' % (
                ref, ' t="str"' if isinstance(v, str) else "", escape(f),
                escape(str(v)))
        if v is None:
            return "<c %s/>" % ref
        if isinstance(v, str):
            return ('<c %s t="inlineStr"><is><t xml:space="preserve">%s</t>'
                    '</is></c>' % (ref, escape(v)))
        return "<c %s><v>%r</v></c>" % (ref, v)

    def xml(self, first):
        rows = []
        for r in sorted({k[0] for k in self.cells} | set(self.heights)):
            h = self.heights.get(r)
            rows.append("<row r=\"%d\"%s>%s</row>" % (
                r, ' ht="%s" customHeight="1"' % h if h else "",
                "".join(self._cell(r, c) for c in sorted(
                    k[1] for k in self.cells if k[0] == r))))
        pane = ""
        if self.freeze:
            pane = ('<pane ySplit="%d" topLeftCell="A%d" '
                    'activePane="bottomLeft" state="frozen"/>'
                    % (self.freeze, self.freeze + 1))
        out = [HEAD, '<worksheet xmlns="%s" xmlns:r="%s">' % (MAIN, REL),
               '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>',
               '<sheetViews><sheetView showGridLines="0"%s '
               'workbookViewId="0">%s</sheetView></sheetViews>' % (
                   ' tabSelected="1"' if first else "", pane),
               '<sheetFormatPr defaultRowHeight="15"/><cols>',
               "".join('<col min="%d" max="%d" width="%s" customWidth="1"/>'
                       % (i, i, w) for i, w in enumerate(self.widths, 1)),
               "</cols><sheetData>", "".join(rows), "</sheetData>"]
        if self.filter:
            out.append('<autoFilter ref="%s"/>' % self.filter)
        if self.merges:
            out.append('<mergeCells count="%d">%s</mergeCells>' % (
                len(self.merges), "".join('<mergeCell ref="%s"/>' % m
                                          for m in self.merges)))
        if self.cond:
            out.append('<conditionalFormatting sqref="%s"><cfRule '
                       'type="expression" dxfId="0" priority="1"><formula>%s'
                       '</formula></cfRule></conditionalFormatting>'
                       % (self.cond[0], escape(self.cond[1])))
        out.append('<pageMargins left="0.4" right="0.4" top="0.4" '
                   'bottom="0.4" header="0.2" footer="0.2"/><pageSetup '
                   'paperSize="9" orientation="landscape" fitToWidth="1" '
                   'fitToHeight="%d"/>' % (0 if self.filter else 1))
        if self.images:
            out.append('<drawing r:id="rId1"/>')
        out.append("</worksheet>")
        return "".join(out)


def _drawing(images):
    out = [HEAD, '<xdr:wsDr xmlns:xdr="%sspreadsheetDrawing" xmlns:a="%smain"'
           ' xmlns:r="%s">' % (DRAW, DRAW, REL)]
    for i, (_, c, r, w, h) in enumerate(images, 1):
        out.append(
            '<xdr:oneCellAnchor><xdr:from><xdr:col>%d</xdr:col><xdr:colOff>0'
            '</xdr:colOff><xdr:row>%d</xdr:row><xdr:rowOff>%d</xdr:rowOff>'
            '</xdr:from><xdr:ext cx="%d" cy="%d"/><xdr:pic><xdr:nvPicPr>'
            '<xdr:cNvPr id="%d" name="img%d"/><xdr:cNvPicPr><a:picLocks '
            'noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr><xdr:blipFill>'
            '<a:blip r:embed="rId%d"/><a:stretch><a:fillRect/></a:stretch>'
            '</xdr:blipFill><xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext '
            'cx="%d" cy="%d"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/>'
            '</a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/>'
            '</xdr:oneCellAnchor>' % (
                c - 1, r - 1, 6 * EMU, w * EMU, h * EMU, i + 1, i, i,
                w * EMU, h * EMU))
    return "".join(out) + "</xdr:wsDr>"


def _rels(items):
    return HEAD + '<Relationships xmlns="%s">%s</Relationships>' % (
        PKG, "".join('<Relationship Id="%s" Type="%s/%s" Target="%s"/>'
                     % (i, REL, kind, target) for i, kind, target in items))


def sheet_names(sites, taken):
    """Valid and unique: 31 characters, without []:*?/\\ or quotes."""
    out, seen = [], {taken.lower()}
    for s in sites:
        base = re.sub(r"[\[\]:*?/\\'\x00-\x1f]", " ", s.name)
        base = re.sub(r"\s+", " ", base).strip() or tr("ch.site")
        name, n = base[:31].strip(), 2
        while name.lower() in seen:
            tail = " (%d)" % n
            name, n = base[:31 - len(tail)].strip() + tail, n + 1
        seen.add(name.lower())
        out.append(name)
    return out


def _logos(sheet, last_col):
    from qgis.PyQt.QtGui import QImage
    c = 2
    for path, h, where in (("logos/uat.png", 44, None),
                           ("logos/fic.png", 44, 3),
                           ("icon.png", 52, last_col)):
        full = os.path.join(PLUGIN_DIR, *path.split("/"))
        img = QImage(full)
        if img.isNull():
            continue
        with open(full, "rb") as fh:
            sheet.images.append((fh.read(), where or c, 1,
                                 int(h * img.width() / img.height()), h))


def _site_sheet(st, site, res, name, figure):
    sh = Sheet(name, [2, 15, 11, 11, 11, 11, 3] + [10] * 10)
    last = 17
    sh.heights[1] = 50
    _logos(sh, last)
    sh.span(2, 2, last, "%s (%d-%d)" % (site.name, site.y0, site.y1),
            st.get(20, True))
    sh.heights[2] = 30
    sh.span(3, 2, last, "Köppen-Geiger: " + world.full(res["kg"]),
            st.get(14, True))
    sh.heights[3] = 22
    band = st.get(fill=world.colour(res["kg"])[1:].upper())
    for c in range(2, last + 1):  # the colour of the type
        sh.put(4, c, None, band)
    sh.heights[4] = 7
    sh.heights[5] = 8

    # ---- monthly table
    head = st.get(11, True, HEADER, True, align="center")
    for c, text in enumerate((tr("tb.month"), "T (°C)", "P (mm)", "2T",
                              tr("tb.dry")), 2):
        sh.put(6, c, text, head)
    sh.heights[6] = 22
    text_s = st.get(11, False, None, True)
    deg = st.get(11, False, None, True, 164, "center")
    mid = st.get(11, False, None, True, align="center")
    yes = tr("tb.yes")
    for i, month in enumerate(tr("months.full").split()):
        r = 7 + i
        t, p = round(site.t[i], 2), round(site.p[i], 1)
        sh.put(r, 2, month, text_s)
        sh.put(r, 3, t, deg)
        sh.put(r, 4, p, deg)
        sh.put(r, 5, round(2 * t, 2), deg, "2*C%d" % r)
        sh.put(r, 6, yes if p < 2 * t else "", mid,
               'IF(D%d<E%d,"%s","")' % (r, r, yes))
        sh.heights[r] = 19
    total = st.get(11, True, TOTAL, True)
    tdeg = st.get(11, True, TOTAL, True, 164, "center")
    tmid = st.get(11, True, TOTAL, True, 1, "center")
    ts = [sh.cells[r, 3][0] for r in range(7, 19)]
    ps = [sh.cells[r, 4][0] for r in range(7, 19)]
    sh.put(19, 2, tr("tb.year"), total)
    sh.put(19, 3, sum(ts) / 12, tdeg, "AVERAGE(C7:C18)")
    sh.put(19, 4, round(sum(ps), 1), tdeg, "SUM(D7:D18)")
    sh.put(19, 5, None, total)
    sh.put(19, 6, sum(p < 2 * t for t, p in zip(ts, ps)), tmid,
           'COUNTIF(F7:F18,"%s")' % yes)
    sh.heights[19] = 22
    sh.cond = ("B7:F18", "$D7<2*$C7")
    sh.images.append((figure, 8, 6, 690, 472))

    # ---- the place
    facts = [(tr("pt.lat"), round(site.lat, 5), 165),
             (tr("pt.lon"), round(site.lon, 5), 165),
             (tr("xl.z"), None if site.z_site is None
              else round(site.z_site), 1),
             (tr("xl.zcell"), None if site.z_cell is None
              else round(site.z_cell), 1),
             (tr("xl.corr"), "%s °C" % num(site.shift) if site.corrected
              else tr("xl.no"), 0)]
    label = st.get(11, True, SOFT, True)
    for i, (k, v, fmt) in enumerate(facts):
        r = 21 + i
        sh.span(r, 2, 4, k, label)
        sh.span(r, 5, 6, v, st.get(11, False, None, True, fmt, "center"))
        sh.heights[r] = 19

    # ---- why this type
    r = 27
    sh.span(r, 2, last, tr("xl.why"), st.get(12, True, HEADER))
    sh.heights[r] = 22
    wrap = st.get(11, wrap=True)
    lines = ["%d. %s" % (n, step(k, a))
             for n, (k, a) in enumerate(res["kg_steps"], 1)]
    from .export import notes_of
    for text in lines + notes_of(res, site) + [tr("ch.src")]:
        r += 1
        sh.span(r, 2, last, text, wrap)
        sh.heights[r] = 18 * (1 + len(text) // 150)
    return sh


def _summary(st, sites, results, names):
    title = tr("xl.summary")
    sh = Sheet(title, [2, 30, 5, 10, 42, 12, 12, 12, 12, 12, 12, 14])
    last = 12
    sh.heights[1] = 50
    _logos(sh, last)
    sh.span(2, 2, last, "Clima-o-rama", st.get(20, True))
    sh.heights[2] = 30
    sh.heights[3] = 8
    head = st.get(11, True, HEADER, True, align="center", wrap=True)
    for c, text in enumerate((
            tr("ch.site"), "", "Köppen", tr("xl.climate"), tr("cp.t"),
            tr("cp.p"), tr("cp.dry"), tr("pt.lat"), tr("pt.lon"),
            tr("xl.z"), tr("pt.sec.period")), 2):
        sh.put(4, c, text, head)
    sh.heights[4] = 48
    for i, (s, res, name) in enumerate(zip(sites, results, names)):
        r, bg = 5 + i, SOFT if i % 2 else None

        def f(fmt=0, align="center", bold=False, fill=bg):
            return st.get(11, bold, fill, True, fmt, align)
        there = "'%s'!" % name
        sh.put(r, 2, s.name, f(align="left", bold=True))
        sh.put(r, 3, None, f(fill=world.colour(res["kg"])[1:].upper()))
        sh.put(r, 4, res["kg"], f(bold=True))
        sh.put(r, 5, world.name(res["kg"]), f(align="left"))
        sh.put(r, 6, s.t_mean, f(164), there + "C19")
        sh.put(r, 7, s.p_year, f(1), there + "D19")
        sh.put(r, 8, sum(s.dry()), f(1), there + "F19")
        sh.put(r, 9, round(s.lat, 5), f(165))
        sh.put(r, 10, round(s.lon, 5), f(165))
        sh.put(r, 11, None if s.z_site is None else round(s.z_site), f(1))
        sh.put(r, 12, "%d-%d" % (s.y0, s.y1), f())
        sh.heights[r] = 20
    sh.filter = "B4:L%d" % (4 + len(sites))
    sh.freeze = 4
    sh.span(6 + len(sites), 2, last, tr("ch.src"), st.get(10))
    return sh


def write(path, sites, results, figures):
    """figures: PNG bytes of the climograph of each place."""
    st = Styles()
    names = sheet_names(sites, tr("xl.summary"))
    sheets = [_summary(st, sites, results, names)]
    for s, r, n, fig in zip(sites, results, names, figures):
        sheets.append(_site_sheet(st, s, r, n, fig))

    types = [HEAD, '<Types xmlns="http://schemas.openxmlformats.org/package/'
             '2006/content-types"><Default Extension="rels" ContentType='
             '"application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="xml" ContentType="application/xml"/>'
             '<Default Extension="png" ContentType="image/png"/>']
    sml = "application/vnd.openxmlformats-officedocument.spreadsheetml."

    def part(name, kind):
        types.append('<Override PartName="/%s" ContentType="%s"/>'
                     % (name, kind))

    part("xl/workbook.xml", sml + "sheet.main+xml")
    part("xl/styles.xml", sml + "styles+xml")
    tmp = path + ".part"
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
            media = {}
            for i, sh in enumerate(sheets, 1):
                z.writestr("xl/worksheets/sheet%d.xml" % i, sh.xml(i == 1))
                part("xl/worksheets/sheet%d.xml" % i, sml + "worksheet+xml")
                if not sh.images:
                    continue
                rel = []
                for j, im in enumerate(sh.images, 1):
                    if im[0] not in media:  # each logo only once
                        media[im[0]] = "image%d.png" % (len(media) + 1)
                        z.writestr("xl/media/" + media[im[0]], im[0],
                                   zipfile.ZIP_STORED)
                    rel.append(("rId%d" % j, "image",
                                "../media/" + media[im[0]]))
                z.writestr("xl/drawings/drawing%d.xml" % i,
                           _drawing(sh.images))
                part("xl/drawings/drawing%d.xml" % i,
                     "application/vnd.openxmlformats-officedocument."
                     "drawing+xml")
                z.writestr("xl/drawings/_rels/drawing%d.xml.rels" % i,
                           _rels(rel))
                z.writestr("xl/worksheets/_rels/sheet%d.xml.rels" % i,
                           _rels([("rId1", "drawing",
                                   "../drawings/drawing%d.xml" % i)]))
            count = range(1, len(sheets) + 1)
            defined = ('<definedNames><definedName name="_xlnm._FilterDatabase'
                       '" localSheetId="0" hidden="1">\'%s\'!$B$4:$L$%d'
                       '</definedName></definedNames>' % (
                           escape(sheets[0].name), 4 + len(sites)))
            z.writestr("xl/workbook.xml", HEAD + (
                '<workbook xmlns="%s" xmlns:r="%s"><sheets>%s</sheets>%s'
                '<calcPr calcId="171027" fullCalcOnLoad="1"/></workbook>' % (
                    MAIN, REL, "".join(
                        '<sheet name="%s" sheetId="%d" r:id="rId%d"/>'
                        % (escape(sheets[i - 1].name), i, i)
                        for i in count), defined)))
            z.writestr("xl/_rels/workbook.xml.rels", _rels(
                [("rId%d" % i, "worksheet", "worksheets/sheet%d.xml" % i)
                 for i in count]
                + [("rId%d" % (len(sheets) + 1), "styles", "styles.xml")]))
            z.writestr("xl/styles.xml", st.xml())
            z.writestr("_rels/.rels", _rels(
                [("rId1", "officeDocument", "xl/workbook.xml")]))
            z.writestr("[Content_Types].xml", "".join(types) + "</Types>")
        os.replace(tmp, path)  # fails if the old one is open in Excel
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
