"""Minimal ES/EN translation table (no Qt Linguist), as in CLAUDIA.

tr(key, *args) returns the text in the current language, formatted with
args. Unknown keys are returned as they are.
"""

LANGS = {"es": "Español", "en": "English"}
_lang = "es"


def set_lang(code):
    global _lang
    _lang = code if code in LANGS else "en"


def lang():
    return _lang


def tr(key, *args):
    entry = STRINGS.get(key)
    text = key if entry is None else entry[0 if _lang == "es" else 1]
    return text % args if args else text


def num(v, nd=1):
    """Number with the decimal mark of the language."""
    if v is None:
        return ""
    if v in (float("inf"), float("-inf")):
        return "∞"
    txt = "%.*f" % (nd, v)
    if float(txt) == 0:
        txt = txt.lstrip("-")
    return txt.replace(".", ",") if _lang == "es" else txt


def step(key, args):
    """A classification step as text: numbers formatted, keys translated."""
    out = []
    for a in args:
        if isinstance(a, str):
            out.append(tr(a))
        elif isinstance(a, int):
            out.append(str(a))
        else:
            out.append(num(a))
    return tr(key, *out)


def months():
    return tr("months").split()


def default_lang():
    """Saved choice, else the QGIS interface language, else English."""
    from qgis.core import QgsSettings
    from qgis.PyQt.QtCore import QLocale
    s = QgsSettings()
    saved = s.value("ClimaORama/lang", "")
    if saved in LANGS:
        return saved
    loc = s.value("locale/userLocale", "") or QLocale().name()
    return "es" if str(loc).lower().startswith("es") else "en"


def save_lang(code):
    from qgis.core import QgsSettings
    QgsSettings().setValue("ClimaORama/lang", code)


# key: (español, english)
STRINGS = {
    "months": ("E F M A M J J A S O N D", "J F M A M J J A S O N D"),
    "months.full": (
        "Enero Febrero Marzo Abril Mayo Junio Julio Agosto Septiembre "
        "Octubre Noviembre Diciembre",
        "January February March April May June July August September October "
        "November December"),
    "tab.home": ("Inicio", "Home"),
    "tab.point": ("1 · Punto", "1 · Point"),
    "tab.chart": ("2 · Climograma", "2 · Climograph"),
    "tab.compare": ("3 · Comparar", "3 · Compare"),
    "tab.export": ("4 · Exportar", "4 · Export"),
    "tab.credits": ("Créditos", "Credits"),
    "home.language": ("Idioma", "Language"),
    "home.subtitle": ("Climogramas y climas de Köppen de todo el mundo",
                      "Climographs and Köppen climates of the whole world"),
    "home.version": ("Versión %s", "Version %s"),
    "ui.required": ("dato obligatorio", "required"),
    "cancel": ("Cancelar", "Cancel"),
    "cancelled": ("Cancelado.", "Cancelled."),

    # ---- point
    "pt.sec.place": ("Lugar", "Place"),
    "pt.sec.place.hint": (
        "Pincha en el mapa o escribe las coordenadas (WGS 84, grados "
        "decimales). El recuadro rojo es la celda de NASA POWER: todo lo que "
        "cae dentro tiene los mismos datos.",
        "Click on the map or type the coordinates (WGS 84, decimal degrees). "
        "The red box is the NASA POWER cell: every place inside it has the "
        "same data."),
    "pt.pick": ("Pinchar en el mapa", "Click on the map"),
    "pt.pick.msg": ("Pincha el punto en el mapa (Esc para volver).",
                    "Click the point on the map (Esc to go back)."),
    "pt.name": ("Nombre del sitio", "Name of the place"),
    "pl.near": ("Cerca de %s", "Near %s"),
    "pl.far": ("A %s km de %s", "%s km from %s"),
    "pt.lat": ("Latitud", "Latitude"),
    "pt.lon": ("Longitud", "Longitude"),
    "pt.show": ("Ver en el mapa", "Show on the map"),
    "pt.cell": ("Celda: %s × %s km aprox.", "Cell: about %s × %s km"),
    "pt.sec.period": ("Periodo", "Period"),
    "pt.sec.period.hint": (
        "Por defecto 1991-2020. NASA POWER empieza en 1981. Con menos de 30 "
        "años no es una normal climática.",
        "1991-2020 by default. NASA POWER starts in 1981. Fewer than 30 "
        "years are not a climate normal."),
    "pt.from": ("Desde", "From"),
    "pt.to": ("Hasta", "To"),
    "pt.sec.alt": ("Altitud", "Elevation"),
    "pt.sec.alt.hint": (
        "La altitud sale sola (Copernicus DEM, 30 m). Si quieres, sirve para "
        "llevar la temperatura de la altitud media de la celda a la de tu "
        "sitio con un gradiente fijo. La lluvia no se toca: en la sierra "
        "seguirá siendo la de toda la celda.",
        "Elevation comes on its own (Copernicus DEM, 30 m). If you want, it "
        "is used to move the temperature from the mean elevation of the cell "
        "to that of your place with a fixed lapse rate. Rain is not changed: "
        "in the mountains it is still that of the whole cell."),
    "pt.z.wait": ("Altitud: buscando...", "Elevation: looking it up..."),
    "pt.z.ok": ("Altitud: %s m (Copernicus DEM)",
                "Elevation: %s m (Copernicus DEM)"),
    "pt.z.none": ("Altitud: sin dato (mar, o no hay conexión con el DEM)",
                  "Elevation: no data (sea, or no connection to the DEM)"),
    "pt.man": ("Poner yo la altitud", "Set the elevation myself"),
    "pt.world": ("Climas del mundo", "Climates of the world"),
    "pt.world.hint": (
        "Un sitio de ejemplo de cada tipo de Köppen-Geiger. Elige uno y se "
        "baja con el periodo de la sección 2.",
        "One example place for each Köppen-Geiger type. Choose one and it is "
        "downloaded with the period of section 2."),
    "pt.world.btn": ("Ir y descargar", "Go and download"),
    "pt.alt": ("Corregir la temperatura por altitud",
               "Correct temperature for elevation"),
    "pt.z": ("Altitud del sitio", "Elevation of the place"),
    "pt.lapse": ("Gradiente", "Lapse rate"),
    "pt.dem": ("Leerla de un DEM del proyecto",
               "Read it from a DEM in the project"),
    "pt.dem.btn": ("Leer", "Read"),
    "pt.dem.no": ("El DEM no tiene dato en ese punto.",
                  "The DEM has no value at that point."),
    "pt.run": ("Descargar y dibujar", "Download and draw"),
    "pt.getting": ("Pidiendo a NASA POWER %s (%s a %s)...",
                   "Asking NASA POWER for %s (%s to %s)..."),
    "pt.cached": ("Esta celda y este periodo ya estaban bajados: no se "
                  "repite la descarga.",
                  "This cell and period were already downloaded."),
    "pt.done": ("%s: %s °C, %s mm. Köppen-Geiger: %s.",
                "%s: %s °C, %s mm. Köppen-Geiger: %s."),
    "pt.years": ("Ojo: son %s años, no una normal de 30.",
                 "Note: %s years, not a 30-year normal."),
    "pt.gaps": ("Ojo: faltan años en algún mes (mínimo %s de %s).",
                "Note: some months lack years (minimum %s of %s)."),
    "pt.noz": ("Falta la altitud del sitio o la de la celda: la temperatura se "
               "queda sin corregir.",
               "The elevation of the place or of the cell is missing: "
               "temperature is left uncorrected."),
    "pt.err.period": ("El año final tiene que ser igual o posterior al "
                      "inicial.",
                      "The last year must not be before the first."),
    "pt.error": ("No ha salido: %s", "It failed: %s"),
    "pw.net": ("NASA POWER no responde o rechaza la petición: %s",
               "NASA POWER did not answer or refused the request: %s"),
    "pw.json": ("La respuesta de NASA POWER no se entiende.",
                "The answer from NASA POWER cannot be read."),
    "pw.missing": ("La respuesta no trae %s.", "The answer lacks %s."),
    "pw.units": ("Unidades de lluvia inesperadas (%s). No las adivino.",
                 "Unexpected rain units (%s). They are not guessed."),
    "pw.few": ("Hay muy pocos años con datos (%s en algún mes).",
               "Too few years with data (%s in some month)."),

    # ---- chart
    "ch.site": ("Sitio", "Place"),
    "ch.style": ("Dibujo", "Style"),
    "ch.bars": ("Barras y línea (Gaussen)", "Bars and line (Gaussen)"),
    "ch.wl": ("Walter-Lieth", "Walter-Lieth"),
    "ch.cd": ("Límite C/D (Köppen-Geiger)", "C/D limit (Köppen-Geiger)"),
    "ch.cd0": ("0 °C (Peel et al., 2007)", "0 °C (Peel et al., 2007)"),
    "ch.cd3": ("−3 °C (Köppen)", "−3 °C (Köppen)"),
    "ch.remove": ("Quitar sitio", "Remove place"),
    "ch.empty": ("Todavía no hay ningún sitio. Pincha uno en la pestaña 1.",
                 "No places yet. Click one in tab 1."),
    "ch.temp": ("Temperatura (°C)", "Temperature (°C)"),
    "ch.rain": ("Precipitación (mm)", "Precipitation (mm)"),
    "ch.head": ("%s  ·  %s a %s", "%s  ·  %s to %s"),
    "ch.sum": ("T media %s °C   ·   P anual %s mm   ·   meses secos: %s",
               "Mean T %s °C   ·   Annual P %s mm   ·   dry months: %s"),
    "ch.none": ("ninguno", "none"),
    "ch.drymonth": ("mes seco (P < 2T)", "dry month (P < 2T)"),
    "ch.dryarea": ("periodo seco", "dry period"),
    "ch.wetarea": ("periodo húmedo", "humid period"),
    "ch.over": ("más de 100 mm (escala 1:10)", "over 100 mm (scale 1:10)"),
    "ch.zsite": ("altitud %s m", "elevation %s m"),
    "ch.zcell": ("media de la celda %s m", "cell mean %s m"),
    "ch.corr": ("T corregida %s °C (%s °C/km)",
                "T corrected %s °C (%s °C/km)"),
    "ch.nocorr": ("T sin corregir", "T not corrected"),
    "ch.src": ("Datos: NASA POWER (MERRA-2), celda de 0,5° × 0,625°",
               "Data: NASA POWER (MERRA-2), 0.5° × 0.625° cell"),

    # ---- classification texts
    "cl.kg": ("Köppen-Geiger (Peel et al., 2007)",
              "Köppen-Geiger (Peel et al., 2007)"),
    "cl.firm": (
        "Firmeza: con cambios de ±1 °C y ±10 % de lluvia la clase "
        "Köppen-Geiger no cambia.",
        "Firmness: changes of ±1 °C and ±10% in rain do not change the "
        "Köppen-Geiger class."),
    "cl.weak": (
        "Firmeza: con cambios de ±1 °C y ±10 %% de lluvia la clase "
        "Köppen-Geiger pasaría a %s. Es un sitio de frontera.",
        "Firmness: with changes of ±1 °C and ±10%% in rain the Köppen-Geiger "
        "class would become %s. This is a borderline place."),
    "cl.weaknote": (
        "(Son cambios de ejemplo, no el error medido de NASA POWER.)",
        "(These are example changes, not the measured error of NASA "
        "POWER.)"),
    "cl.zgap": (
        "Ojo con la altitud: tu sitio está a %s m y la celda, de media, a %s "
        "m. Este clima es el de la celda, y el tuyo puede ser otro.",
        "Mind the elevation: your place is at %s m and the cell, on average, "
        "at %s m. This is the climate of the cell; yours may differ."),
    "cl.exp.ok": ("Ejemplo de %s: sale lo esperado.",
                  "Example of %s: as expected."),
    "cl.exp.no": (
        "Ejemplo de %s, pero con estos datos sale %s. La celda es grande y el "
        "periodo no es el mismo que el del mapa del que salió el ejemplo.",
        "Example of %s, but these data give %s. The cell is large and the "
        "period is not that of the map the example comes from."),
    "kg.amjjas": ("abril a septiembre", "April to September"),
    "kg.ondjfm": ("octubre a marzo", "October to March"),
    "kg.half": ("Semestre cálido: %s. Ahí cae el %s %% de la lluvia.",
                "Warm half of the year: %s. It gets %s%% of the rain."),
    "kg.thr": ("Umbral de aridez = %s; por 10 = %s mm. Llueven %s mm.",
               "Aridity threshold = %s; times 10 = %s mm. Rain: %s mm."),
    "kg.bw": ("Llueve menos de la mitad del umbral (%s mm): desierto, BW.",
              "Less than half the threshold (%s mm): desert, BW."),
    "kg.bs": ("Llueve menos que el umbral, pero más de la mitad (%s mm): "
              "estepa, BS.",
              "Below the threshold but over half of it (%s mm): steppe, BS."),
    "kg.h": ("T media anual %s °C, 18 o más: cálido, h.",
             "Mean annual T %s °C, 18 or more: hot, h."),
    "kg.k": ("T media anual %s °C, menos de 18: frío, k.",
             "Mean annual T %s °C, under 18: cold, k."),
    "kg.notb": ("Supera el umbral: no es un clima seco (B).",
                "Above the threshold: not a dry climate (B)."),
    "kg.a": ("Mes más frío %s °C, 18 o más: tropical, A.",
             "Coldest month %s °C, 18 or more: tropical, A."),
    "kg.af": ("Mes más seco %s mm, 60 o más: sin estación seca, f.",
              "Driest month %s mm, 60 or more: no dry season, f."),
    "kg.am": ("Mes más seco %s mm, por debajo de 60 pero por encima de "
              "100 − P/25 (%s): monzónico, m.",
              "Driest month %s mm, under 60 but not under 100 − P/25 (%s): "
              "monsoon, m."),
    "kg.aw": ("Mes más seco %s mm, por debajo de 100 − P/25 (%s): sabana, w.",
              "Driest month %s mm, under 100 − P/25 (%s): savanna, w."),
    "kg.et": ("Mes más cálido %s °C, entre 0 y 10: tundra, ET.",
              "Warmest month %s °C, between 0 and 10: tundra, ET."),
    "kg.ef": ("Mes más cálido %s °C, 0 o menos: hielo, EF.",
              "Warmest month %s °C, 0 or less: frost, EF."),
    "kg.c": ("Mes más frío %s °C, entre %s y 18: templado, C.",
             "Coldest month %s °C, between %s and 18: temperate, C."),
    "kg.d": ("Mes más frío %s °C, %s o menos: frío, D.",
             "Coldest month %s °C, %s or less: cold, D."),
    "kg.s": ("Verano seco: el mes más seco del semestre cálido (%s mm) baja "
             "de 40 mm y de un tercio del más lluvioso del frío (%s mm): s.",
             "Dry summer: the driest month of the warm half (%s mm) is under "
             "40 mm and under a third of the wettest of the cold half (%s "
             "mm): s."),
    "kg.w": ("Invierno seco: el mes más seco del semestre frío (%s mm) no "
             "llega a un décimo del más lluvioso del cálido (%s mm): w.",
             "Dry winter: the driest month of the cold half (%s mm) is under "
             "a tenth of the wettest of the warm half (%s mm): w."),
    "kg.f": ("Ni verano ni invierno secos: f.",
             "Neither dry summer nor dry winter: f."),
    "kg.ta": ("Mes más cálido %s °C, 22 o más: a.",
              "Warmest month %s °C, 22 or more: a."),
    "kg.tb": ("Mes más cálido %s °C, menos de 22, y %s meses por encima de "
              "10 °C (4 o más): b.",
              "Warmest month %s °C, under 22, and %s months over 10 °C (4 or "
              "more): b."),
    "kg.tc": ("Solo %s meses por encima de 10 °C (menos de 4): c.",
              "Only %s months over 10 °C (fewer than 4): c."),
    "kg.td": ("Mes más frío %s °C, por debajo de −38: d.",
              "Coldest month %s °C, under −38: d."),

    # ---- compare
    "cp.a": ("Primer sitio", "First place"),
    "cp.b": ("Segundo sitio", "Second place"),
    "cp.hint": ("Los dos dibujos usan la misma escala.",
                "Both charts use the same scale."),
    "cp.need": ("Hacen falta dos sitios. Descárgalos en la pestaña 1.",
                "Two places are needed. Download them in tab 1."),
    "cp.same": ("Los dos puntos caen en la misma celda de NASA POWER: los "
                "datos son los mismos, la comparación no dice nada%s.",
                "Both points are in the same NASA POWER cell: the data are "
                "the same and the comparison says nothing%s."),
    "cp.same.alt": (" (salvo la corrección por altitud)",
                    " (except for the elevation correction)"),
    "cp.period": ("Los periodos no coinciden (%s y %s).",
                  "The periods differ (%s and %s)."),
    "cp.diff": ("Diferencia (2 − 1)", "Difference (2 − 1)"),
    "cp.t": ("T media anual (°C)", "Mean annual T (°C)"),
    "cp.tc": ("Mes más frío (°C)", "Coldest month (°C)"),
    "cp.th": ("Mes más cálido (°C)", "Warmest month (°C)"),
    "cp.osc": ("Oscilación anual (°C)", "Annual range (°C)"),
    "cp.p": ("Precipitación anual (mm)", "Annual precipitation (mm)"),
    "cp.dry": ("Meses secos", "Dry months"),

    # ---- export
    "ex.which": ("Sitios que se exportan", "Places to export"),
    "ex.hint": ("El dibujo sale con el estilo elegido en la pestaña 2.",
                "The chart uses the style chosen in tab 2."),
    "ex.folder": ("Carpeta", "Folder"),
    "ex.png": ("PNG (300 ppp)", "PNG (300 dpi)"),
    "ex.svg": ("SVG (para retocar)", "SVG (editable)"),
    "ex.pdf": ("PDF: ficha con climograma, tabla y clasificación explicada",
               "PDF: sheet with climograph, table and explained class"),
    "ex.xlsx": (
        "Excel: una hoja por sitio con tabla, climograma y clasificación",
        "Excel: one sheet per place with table, climograph and type"),
    "ex.err.open": ("No se ha podido escribir %s. Si está abierto en Excel, "
                    "ciérralo y repite.",
                    "Could not write %s. If it is open in Excel, close it "
                    "and try again."),
    "xl.summary": ("Resumen", "Summary"),
    "xl.climate": ("Clima", "Climate"),
    "xl.z": ("Altitud del sitio (m)", "Elevation of the place (m)"),
    "xl.zcell": ("Altitud media de la celda (m)",
                 "Mean elevation of the cell (m)"),
    "xl.corr": ("Corrección de T por altitud", "T correction for elevation"),
    "xl.no": ("no", "no"),
    "xl.why": ("Por qué es este clima", "Why it is this climate"),
    "ex.csv": ("CSV con los datos mensuales", "CSV with the monthly data"),
    "ex.gpkg": ("GeoPackage con los puntos y su clima",
                "GeoPackage with the points and their climate"),
    "ex.run": ("Exportar", "Export"),
    "ex.layer": ("Añadir los puntos al proyecto",
                 "Add the points to the project"),
    "ex.saved": ("Guardado: %s", "Saved: %s"),
    "ex.added": ("Capa añadida al proyecto: %s puntos.",
                 "Layer added to the project: %s points."),
    "ex.err.none": ("Marca al menos un sitio.", "Check at least one place."),
    "ex.err.folder": ("Elige una carpeta que exista.",
                      "Choose an existing folder."),
    "ex.err.format": ("Marca al menos un formato.",
                      "Check at least one format."),
    "ex.err.write": ("No se ha podido escribir %s",
                     "Could not write %s"),
    "ex.layername": ("Clima-o-rama: puntos", "Clima-o-rama: points"),
    "tb.month": ("Mes", "Month"),
    "tb.year": ("Año", "Year"),
    "tb.dry": ("Seco", "Dry"),
    "tb.yes": ("sí", "yes"),

    # ---- dimetrodon effect
    "fx.on": ("Dimetrodones on", "Dimetrodons on"),
    "fx.off": ("Dimetrodones off", "Dimetrodons off"),

    # ---- credits
    "cr.present": ("UAT Y FIC PRESENTAN", "UAT AND FIC PRESENT"),
    "cr.tagline": ("LOS CLIMAS DEL MUNDO EN UN SOLO CLIC",
                   "THE CLIMATES OF THE WORLD IN A SINGLE CLICK"),
    "cr.by": ("UN PLUGIN DE", "A PLUGIN BY"),
    "cr.data": ("CON LA LLUVIA Y EL CALOR DE", "RAIN AND HEAT BY"),
    "cr.other": ("OTRAS IDEAS", "OTHER IDEAS"),
    "cr.all": ("Otros de nuestros plugins en plugins.qgis.org",
               "More of our plugins at plugins.qgis.org"),
}
