"""Equal means after omitting an issued cell. Keep all four observed weather sites."""

import numpy as np
from changeaccum import memory
from weather_lock import run

MODES = ("omit_west", "omit_south", "omit_north")
COLUMNS = (2, 1, 0)


def departure(w, regional):
    d = w.past.reshape(7, 96).mean(axis=1)
    d -= d.mean()
    power = d[:-1] @ d[:-1]
    retention = np.clip(d[:-1] @ d[1:] / power, 0, 1) if power else 0.0
    return memory(w.cycle, regional, retention)


def components(w, k):
    x = np.delete(w.cells, COLUMNS[MODES.index(k)], axis=1).mean(axis=1)
    return x, departure(w, x)


def predict(w):
    full = 0.5 * (w.join(w.regional) + departure(w, w.regional))
    result = {"fixed": full}
    for name in MODES:
        x, delta = components(w, name)
        result[name] = 0.5 * (w.join(x) + delta)
    return result


if __name__ == "__main__":
    run("changecells", predict)
