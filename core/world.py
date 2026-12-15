"""The 30 Köppen-Geiger types: name, colour and one example place.

Colours: those of the world maps of Peel et al. (2007) and Beck et al.
(2018). Example places: chosen so that the NASA POWER cell around them is as
pure as possible in the world map of Rubel et al. (2017),
doi 10.1127/metz/2016/0816; the last number is the share (%) of the cell
that has that type there. Csc and Cwc have no pure cell anywhere.
"""

TYPES = {
    # code: (rgb, Spanish name, English name,
    #        (place es, place en, lat, lon, share))
    "Af": ("#0000ff", "tropical de selva", "tropical rainforest",
           ("Iquitos, Perú", "Iquitos, Peru", -3.75, -73.25, 100)),
    "Am": ("#0078ff", "tropical monzónico", "tropical monsoon",
           ("Duala, Camerún", "Douala, Cameroon", 4.05, 9.70, 100)),
    "Aw": ("#46aafa", "tropical de sabana", "tropical savanna",
           ("Brasilia, Brasil", "Brasília, Brazil", -15.80, -47.90, 100)),
    "BWh": ("#ff0000", "desierto cálido", "hot desert",
            ("El Cairo, Egipto", "Cairo, Egypt", 30.04, 31.24, 100)),
    "BWk": ("#ff9696", "desierto frío", "cold desert",
            ("Turfán, China", "Turpan, China", 42.95, 89.20, 100)),
    "BSh": ("#f5a500", "estepa cálida", "hot steppe",
            ("Niamey, Níger", "Niamey, Niger", 13.51, 2.12, 90)),
    "BSk": ("#ffdc64", "estepa fría", "cold steppe",
            ("Zaragoza, España", "Zaragoza, Spain", 41.65, -0.89, 100)),
    "Csa": ("#ffff00", "mediterráneo de verano cálido",
            "hot-summer Mediterranean",
            ("Sevilla, España", "Seville, Spain", 37.39, -5.99, 100)),
    "Csb": ("#c8c800", "mediterráneo de verano suave",
            "warm-summer Mediterranean",
            ("Portland, EE. UU.", "Portland, USA", 45.50, -122.68, 100)),
    "Csc": ("#969600", "mediterráneo de verano fresco y corto",
            "cold-summer Mediterranean",
            ("Lago Blanco, Argentina", "Lago Blanco, Argentina",
             -45.95, -71.25, 64)),
    "Cwa": ("#96ff96", "templado de invierno seco y verano cálido",
            "temperate, dry winter, hot summer",
            ("Lucknow, India", "Lucknow, India", 26.85, 80.95, 99)),
    "Cwb": ("#64c864", "templado de invierno seco y verano suave",
            "temperate, dry winter, warm summer",
            ("Adís Abeba, Etiopía", "Addis Ababa, Ethiopia", 9.03, 38.74,
             100)),
    "Cwc": ("#329632", "templado de invierno seco y verano fresco",
            "temperate, dry winter, cold summer",
            ("Puna de Salta, Argentina", "Puna of Salta, Argentina",
             -24.50, -66.80, 38)),
    "Cfa": ("#c8ff50", "subtropical húmedo", "humid subtropical",
            ("Atlanta, EE. UU.", "Atlanta, USA", 33.75, -84.39, 100)),
    "Cfb": ("#64ff50", "oceánico templado", "temperate oceanic",
            ("Londres, Reino Unido", "London, United Kingdom", 51.50,
             -0.12, 100)),
    "Cfc": ("#32c800", "oceánico subpolar", "subpolar oceanic",
            ("Tórshavn, Islas Feroe", "Tórshavn, Faroe Islands", 62.00,
             -6.77, 80)),
    "Dsa": ("#ff00ff", "continental de verano seco y cálido",
            "continental, dry hot summer",
            ("Urzhar, Kazajistán", "Urzhar, Kazakhstan", 47.09, 81.63, 77)),
    "Dsb": ("#c800c8", "continental de verano seco y suave",
            "continental, dry warm summer",
            ("Sivas, Turquía", "Sivas, Türkiye", 39.75, 37.00, 98)),
    "Dsc": ("#963296", "subártico de verano seco",
            "subarctic, dry summer",
            ("Cherski, Rusia", "Chersky, Russia", 68.75, 161.30, 100)),
    "Dsd": ("#966496", "subártico de verano seco e invierno extremo",
            "subarctic, dry summer, extreme winter",
            ("Deputatski, Rusia", "Deputatsky, Russia", 69.30, 139.90,
             100)),
    "Dwa": ("#aaafff", "continental de invierno seco y verano cálido",
            "continental, dry winter, hot summer",
            ("Shenyang, China", "Shenyang, China", 41.80, 123.40, 100)),
    "Dwb": ("#5a78dc", "continental de invierno seco y verano suave",
            "continental, dry winter, warm summer",
            ("Jabárovsk, Rusia", "Khabarovsk, Russia", 48.48, 135.08, 100)),
    "Dwc": ("#4b50b4", "subártico de invierno seco",
            "subarctic, dry winter",
            ("Mohe, China", "Mohe, China", 53.48, 122.37, 100)),
    "Dwd": ("#320087", "subártico de invierno seco y extremo",
            "subarctic, dry extreme winter",
            ("Montes de Verjoyansk, Rusia", "Verkhoyansk Range, Russia",
             64.00, 136.00, 100)),
    "Dfa": ("#00ffff", "continental húmedo de verano cálido",
            "humid continental, hot summer",
            ("Chicago, EE. UU.", "Chicago, USA", 41.88, -87.63, 100)),
    "Dfb": ("#37c8ff", "continental húmedo de verano suave",
            "humid continental, warm summer",
            ("Moscú, Rusia", "Moscow, Russia", 55.75, 37.62, 100)),
    "Dfc": ("#007d7d", "subártico húmedo", "subarctic",
            ("Yellowknife, Canadá", "Yellowknife, Canada", 62.45, -114.37,
             100)),
    "Dfd": ("#00465f", "subártico de invierno extremo",
            "subarctic, extreme winter",
            ("Verjoyansk, Rusia", "Verkhoyansk, Russia", 67.55, 133.39,
             100)),
    "ET": ("#b2b2b2", "tundra", "tundra",
           ("Iqaluit, Canadá", "Iqaluit, Canada", 63.75, -68.52, 100)),
    "EF": ("#666666", "hielo perpetuo", "ice cap",
           ("Vostok, Antártida", "Vostok, Antarctica", -78.46, 106.84,
            100)),
}


def colour(code):
    return TYPES[code][0]


def name(code):
    from .i18n import lang
    return TYPES[code][1 if lang() == "es" else 2]


def full(code):
    """'Csa, mediterráneo de verano cálido'"""
    return "%s, %s" % (code, name(code))


def example(code):
    """(place, lat, lon, share)"""
    from .i18n import lang
    e = TYPES[code][3]
    return e[0 if lang() == "es" else 1], e[2], e[3], e[4]
