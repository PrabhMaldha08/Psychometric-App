
import bisect

import config
from engine import storage


def band_from_value(value, cuts):
    return config.BANDS[bisect.bisect_right(cuts, value)]


def percentile(value, population):
    if not population:
        return None
    below = sum(1 for v in population if v < value)
    equal = sum(1 for v in population if v == value)
    return round(100 * (below + 0.5 * equal) / len(population))


class Norms:
    def __init__(self, group):
        df = storage.load_attempts(include_simulated=False, group=group)
        self.sample = len(df)
        self.ready = self.sample >= config.MIN_NORM_SAMPLE
        self.columns = {c: df[c].dropna().tolist() for c in
                        ["reasoning_pct", "logical_pct", "numerical_pct", "verbal_pct", "situation_pct"]} if self.ready else {}

    def rate(self, column, pct):
        """Return {'pct', 'percentile', 'band', 'provisional'}."""
        if self.ready:
            p = percentile(pct, self.columns[column])
            return {"pct": pct, "percentile": p, "band": band_from_value(p, config.PERCENTILE_CUTS), "provisional": False}
        return {"pct": pct, "percentile": None, "band": band_from_value(pct, config.CRITERION_CUTS), "provisional": True}
