"""The Köppen-Geiger type of a place, and how firm it is."""

from . import koppen


def run(site, cd=0.0):
    t, p = site.t, site.p
    kg, kg_steps = koppen.classify(t, p, cd)
    # what happens with small changes in the data (not an error estimate)
    other = set()
    for dt in (-1.0, 0.0, 1.0):
        for f in (0.9, 1.0, 1.1):
            other.add(koppen.classify([v + dt for v in t],
                                      [v * f for v in p], cd)[0])
    other.discard(kg)
    return {"kg": kg, "kg_steps": kg_steps, "other": sorted(other)}
