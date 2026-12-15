"""Home tab: logos, artwork, language selector and instructions."""

import configparser
import os

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtGui import QPixmap
from qgis.PyQt.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QLabel,
                                 QTextBrowser, QVBoxLayout, QWidget)

from ..core import i18n
from ..core.compat import qenum
from .translatable import Translatable

PLUGIN_DIR = os.path.dirname(os.path.dirname(__file__))
LOGO_HEIGHT = 64


def plugin_version():
    cp = configparser.ConfigParser()
    try:
        cp.read(os.path.join(PLUGIN_DIR, "metadata.txt"), encoding="utf-8")
        return cp.get("general", "version")
    except Exception:
        return "?"


HTML = {
    "es": """
<h3>Qué hace</h3>
<p>Pinchas un punto en el mapa, baja de NASA POWER la temperatura y la lluvia
mensuales, dibuja el climograma con los meses secos y te dice qué clima de
<b>Köppen-Geiger</b> es, explicado paso a paso. Vale para todo el mundo.</p>

<h3>Cómo se usa</h3>
<ol>
<li><b>Pestaña 1 · Punto.</b> Pincha en el mapa o escribe las coordenadas,
elige el periodo y pulsa <i>Descargar y dibujar</i>. La altitud sale sola, y
el nombre también: el de la ciudad más cercana (lo puedes cambiar). En
<i>Climas del mundo</i> tienes un sitio de ejemplo de cada uno de los 30
tipos.</li>
<li><b>Pestaña 2 · Climograma.</b> Dos dibujos: barras y línea, o
Walter-Lieth. Debajo, la tabla y la clasificación paso a paso.</li>
<li><b>Pestaña 3 · Comparar.</b> Dos sitios con la misma escala.</li>
<li><b>Pestaña 4 · Exportar.</b> PNG, SVG, ficha en PDF, Excel, CSV, GeoPackage o
capa de puntos en el proyecto, con el color de cada tipo de clima.</li>
</ol>
<p><b>Dimetrodones on / off:</b> en la portada y en la barra de Clima-o-rama. Una
familia de dimetrodones sigue al cursor por todo QGIS. Viene apagado.</p>

<h3>Antes de fiarte</h3>
<ul>
<li><b>No es una estación.</b> Es un reanálisis (MERRA-2) con celdas de 0,5° ×
0,625°, unas decenas de kilómetros de lado. Todo lo que cae dentro de una
celda tiene el mismo clima. En la sierra y en la costa puede quedar lejos de
la realidad.</li>
<li><b>Altitud.</b> Si tu sitio está 300 m o más por encima o por debajo de la
media de la celda, el plugin te avisa. Puedes corregir la temperatura con un
gradiente fijo (viene apagado), pero la lluvia sigue siendo la de toda la
celda.</li>
<li><b>Sitios de frontera.</b> Si un cambio pequeño en los datos cambia la
clase, el plugin te lo dice.</li>
<li>Si tienes una estación buena cerca, usa la estación.</li>
</ul>

<h3>Reglas</h3>
<ul>
<li><b>Mes seco (Gaussen):</b> la lluvia en mm es menor que el doble de la
temperatura en °C. Por eso el eje de la lluvia va al doble que el de la
temperatura.</li>
<li><b>Walter-Lieth:</b> por encima de 100 mm la escala se encoge diez veces.
En el hemisferio sur el año empieza en julio.</li>
<li><b>Köppen-Geiger:</b> los criterios de Peel et al. (2007). El límite entre
C y D se puede poner en 0 o en −3 °C. Los colores son los de los mapas
mundiales de Peel et al. (2007) y Beck et al. (2018).</li>
<li><b>Climas del mundo:</b> los ejemplos se eligieron con el mapa de Rubel et
al. (2017), buscando celdas enteras del mismo clima. De Csc y Cwc no las hay:
son climas de montaña, con manchas más pequeñas que una celda. Si con los datos
de NASA POWER sale otro tipo, el plugin lo dice.</li>
</ul>

<h3>Referencias</h3>
<p>Beck, H. E. et al. (2018). Scientific Data, 5, 180214.
<a href="https://doi.org/10.1038/sdata.2018.214">10.1038/sdata.2018.214</a><br>
Peel, M. C., Finlayson, B. L. y McMahon, T. A. (2007). Hydrology and Earth
System Sciences, 11, 1633-1644.
<a href="https://doi.org/10.5194/hess-11-1633-2007">10.5194/hess-11-1633-2007</a><br>
Rubel, F., Brugger, K., Haslinger, K. y Auer, I. (2017). Meteorologische
Zeitschrift.
<a href="https://doi.org/10.1127/metz/2016/0816">10.1127/metz/2016/0816</a>
</p>
<p>Nombres de ciudades: GeoNames
(<a href="https://www.geonames.org/">geonames.org</a>), CC BY 4.0, con cambios.
Altitud: Copernicus DEM GLO-30 (ESA).
Datos: NASA Prediction Of Worldwide Energy Resources (POWER),
<a href="https://power.larc.nasa.gov/">power.larc.nasa.gov</a>.</p>
""",
    "en": """
<h3>What it does</h3>
<p>Click a point on the map: it downloads monthly temperature and rain from
NASA POWER, draws the climograph with the dry months and gives the
<b>Köppen-Geiger</b> climate, explained step by step. It works for the whole
world.</p>

<h3>How to use it</h3>
<ol>
<li><b>Tab 1 · Point.</b> Click on the map or type the coordinates, choose the
period and press <i>Download and draw</i>. Elevation comes on its own,
and so does the name: that of the nearest town (you can change it).
<i>Climates of the world</i> has an example place for each of the 30
types.</li>
<li><b>Tab 2 · Climograph.</b> Two styles: bars and line, or Walter-Lieth.
Below, the table and the classification step by step.</li>
<li><b>Tab 3 · Compare.</b> Two places with the same scale.</li>
<li><b>Tab 4 · Export.</b> PNG, SVG, PDF sheet, Excel, CSV, GeoPackage or a point
layer in the project, with the colour of each climate type.</li>
</ol>
<p><b>Dimetrodons on / off:</b> on the cover and in the Clima-o-rama toolbar. A
family of dimetrodons follows the cursor all over QGIS. Off by default.</p>

<h3>Before you trust it</h3>
<ul>
<li><b>It is not a weather station.</b> It is a reanalysis (MERRA-2) with cells
of 0.5° × 0.625°, some tens of kilometres wide. Every place inside a cell has
the same climate. In mountains and on the coast it can be far from
reality.</li>
<li><b>Elevation.</b> If your place is 300 m or more above or below the mean of
the cell, the plugin warns you. Temperature can be corrected with a fixed lapse
rate (off by default), but rain is still that of the whole cell.</li>
<li><b>Borderline places.</b> If a small change in the data changes the class,
the plugin tells you.</li>
<li>If there is a good station nearby, use the station.</li>
</ul>

<h3>Rules</h3>
<ul>
<li><b>Dry month (Gaussen):</b> rain in mm is less than twice the temperature in
°C. That is why the rain axis runs at double the temperature axis.</li>
<li><b>Walter-Lieth:</b> above 100 mm the scale is ten times shorter. In the
southern hemisphere the year starts in July.</li>
<li><b>Köppen-Geiger:</b> the criteria of Peel et al. (2007). The limit between
C and D can be 0 or −3 °C. Colours are those of the world maps of Peel et al.
(2007) and Beck et al. (2018).</li>
<li><b>Climates of the world:</b> the examples were chosen with the map of Rubel
et al. (2017), looking for whole cells of the same climate. There are none for
Csc and Cwc: they are mountain climates, in patches smaller than a cell. If NASA
POWER data give another type, the plugin says so.</li>
</ul>

<h3>References</h3>
<p>Beck, H. E. et al. (2018). Scientific Data, 5, 180214.
<a href="https://doi.org/10.1038/sdata.2018.214">10.1038/sdata.2018.214</a><br>
Peel, M. C., Finlayson, B. L. and McMahon, T. A. (2007). Hydrology and Earth
System Sciences, 11, 1633-1644.
<a href="https://doi.org/10.5194/hess-11-1633-2007">10.5194/hess-11-1633-2007</a><br>
Rubel, F., Brugger, K., Haslinger, K. and Auer, I. (2017). Meteorologische
Zeitschrift.
<a href="https://doi.org/10.1127/metz/2016/0816">10.1127/metz/2016/0816</a>
</p>
<p>Town names: GeoNames (<a href="https://www.geonames.org/">geonames.org</a>),
CC BY 4.0, with changes. Elevation: Copernicus DEM GLO-30 (ESA).
Data: NASA Prediction Of Worldwide Energy Resources (POWER),
<a href="https://power.larc.nasa.gov/">power.larc.nasa.gov</a>.</p>
""",
}


class HomeTab(QWidget, Translatable):
    languageChanged = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        strip = QFrame()
        hl = QHBoxLayout(strip)
        hl.setContentsMargins(16, 10, 16, 10)
        for i, name in enumerate(("uat.png", "fic.png")):
            lab = QLabel()
            pm = QPixmap(os.path.join(PLUGIN_DIR, "logos", name))
            if not pm.isNull():
                lab.setPixmap(pm.scaledToHeight(
                    LOGO_HEIGHT, Qt.TransformationMode.SmoothTransformation))
            if i:
                hl.addSpacing(18)
            hl.addWidget(lab)
        hl.addStretch()
        art = QLabel()
        pm = QPixmap(os.path.join(PLUGIN_DIR, "art", "logo.png"))
        if not pm.isNull():
            art.setPixmap(pm.scaledToHeight(
                int(LOGO_HEIGHT * 1.5),
                Qt.TransformationMode.SmoothTransformation))
        hl.addWidget(art)
        lay.addWidget(strip)

        head = QHBoxLayout()
        tbox = QVBoxLayout()
        tbox.addWidget(QLabel("<span style='font-size:18pt; "
                              "font-weight:600'>Clima-o-rama</span>"))
        self.subtitle = QLabel()
        self._t(self.subtitle.setText, "home.subtitle")
        self.version = QLabel()
        self._t(self.version.setText, "home.version", plugin_version())
        tbox.addWidget(self.subtitle)
        tbox.addWidget(self.version)
        head.addLayout(tbox)
        head.addStretch()
        self.lbl_lang = QLabel()
        self._t(self.lbl_lang.setText, "home.language")
        self.cb_lang = QComboBox()
        for code, name in i18n.LANGS.items():
            self.cb_lang.addItem(name, code)
        self.cb_lang.setCurrentIndex(self.cb_lang.findData(i18n.lang()))
        self.cb_lang.currentIndexChanged.connect(self._lang_changed)
        head.addWidget(self.lbl_lang)
        head.addWidget(self.cb_lang)
        lay.addLayout(head)

        self.text = QTextBrowser()
        self.text.setOpenExternalLinks(True)
        lay.addWidget(self.text, 1)
        self._retranslate_extra()

    def _lang_changed(self):
        code = self.cb_lang.currentData()
        i18n.set_lang(code)
        try:
            i18n.save_lang(code)
        except Exception as e:  # the choice still applies to this session
            from qgis.core import QgsMessageLog, Qgis
            QgsMessageLog.logMessage("Language not saved: %s" % e, "Clima-o-rama",
                                     qenum(Qgis, "MessageLevel", "Warning"))
        self.languageChanged.emit(code)

    def _retranslate_extra(self):
        self.text.setHtml(HTML[i18n.lang()])
        idx = self.cb_lang.findData(i18n.lang())
        if idx != self.cb_lang.currentIndex():
            self.cb_lang.blockSignals(True)
            self.cb_lang.setCurrentIndex(idx)
            self.cb_lang.blockSignals(False)
