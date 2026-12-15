import os

from qgis.PyQt.QtGui import QIcon

try:  # Qt6
    from qgis.PyQt.QtGui import QAction
except ImportError:  # Qt5
    from qgis.PyQt.QtWidgets import QAction

ICON = os.path.join(os.path.dirname(__file__), "icon.png")
MENU = "&Clima-o-rama"


class ClimaORamaPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.dialog = None
        self.toolbar = None
        self.effect = None
        self.fx_action = None

    def initGui(self):  # noqa: N802
        self.action = QAction(QIcon(ICON), "Clima-o-rama",
                              self.iface.mainWindow())
        self.action.setObjectName("clima_o_rama_open")
        self.action.setToolTip("Clima-o-rama: climograma y clasificación "
                               "de Köppen de un punto del mapa")
        self.action.triggered.connect(lambda *_: self.run())
        self.toolbar = self.iface.addToolBar("Clima-o-rama")
        if self.toolbar is not None:
            self.toolbar.setObjectName("ClimaORamaToolbar")
            self.toolbar.addAction(self.action)
        self.iface.addPluginToMenu(MENU, self.action)
        self._effect()

    def _effect(self):
        """Switch of the dimetrodon effect. It is in the toolbar and the
        menu too, because the effect goes on with the window closed."""
        from .core import i18n
        from .gui.dimetrodon import DimetrodonEffect
        i18n.set_lang(i18n.default_lang())
        self.effect = DimetrodonEffect(self.iface.mainWindow())
        self.fx_action = QAction(i18n.tr("fx.off"),
                                 self.iface.mainWindow())
        self.fx_action.setObjectName("clima_o_rama_dimetrodon")
        self.fx_action.setCheckable(True)
        self.fx_action.toggled.connect(self.effect.set_on)
        self.effect.toggled.connect(self._fx_changed)
        if self.toolbar is not None:
            self.toolbar.addAction(self.fx_action)
        self.iface.addPluginToMenu(MENU, self.fx_action)

    def _fx_changed(self, on):
        from .core.i18n import tr
        self.fx_action.setChecked(on)
        self.fx_action.setText(tr("fx.on" if on else "fx.off"))

    def unload(self):
        if self.action:
            self.iface.removePluginMenu(MENU, self.action)
        if self.fx_action:
            self.iface.removePluginMenu(MENU, self.fx_action)
            self.fx_action.deleteLater()
            self.fx_action = None
        if self.effect is not None:
            self.effect.close()
            self.effect.deleteLater()
            self.effect = None
        if self.toolbar is not None:
            self.toolbar.deleteLater()
            self.toolbar = None
        if self.dialog:
            self.dialog.cleanup()
            self.dialog.close()
            self.dialog.deleteLater()
            self.dialog = None

    def run(self, tab=0):
        from .gui.main_dialog import ClimaDialog
        if self.dialog is None:
            self.dialog = ClimaDialog(self.iface, self.effect,
                                      self.iface.mainWindow())
            self.dialog.setWindowIcon(QIcon(ICON))
            self.dialog.tabs.setCurrentIndex(tab or 0)
        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()
