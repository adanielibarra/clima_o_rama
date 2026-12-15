def classFactory(iface):  # noqa: N802 (QGIS API name)
    from .plugin import ClimaORamaPlugin
    return ClimaORamaPlugin(iface)
