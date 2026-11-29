"""NOAA's WaveWatch III wave forecast at a point, through an ERDDAP griddap
server (such as PacIOOS's `ww3_global`, the global 0.5-degree run, about six
days ahead). A global adapter.

Stored under source `ww3`, site "<lat>,<lon>" (the grid point asked for, lon
in 0-360 as the dataset has it), in this app's parameter names: wave_height
(m, from Thgt, the significant height), wave_period_peak (s, Tper) and
wave_direction (degrees true it comes from, Tdir). Each fetch stores every
hour from the start asked for to the dataset's last; later forecasts replace
earlier ones.

References: ref:ww3_global_erddap (references.toml).
"""

from __future__ import annotations

import csv
import io
from datetime import datetime, timezone
from urllib.parse import quote

from fdmr_store import Store, Value

from . import http
from .units import PLAUSIBLE, iso_utc

SOURCE = "ww3"
VARIABLES = {"wave_height": ("Thgt", "m"), "wave_period_peak": ("Tper", "s"), "wave_direction": ("Tdir", "deg")}


def query(server: str, dataset: str, lat: float, lon: float, since: int) -> str:
    t0 = datetime.fromtimestamp(since, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sel = f"[({t0}):1:(last)][(0.0)][({lat})][({lon})]"
    return f"{server.rstrip('/')}/griddap/{dataset}.csv?" + ",".join(quote(f"{v}{sel}", safe="(),:") for v, _ in VARIABLES.values())


def parse(text: str) -> dict[str, list[Value]]:
    rows = list(csv.reader(io.StringIO(text)))
    head = rows[0]
    out: dict[str, list[Value]] = {p: [] for p in VARIABLES}
    for r in rows[2:]:  # past the units row
        if len(r) != len(head):
            continue
        t = iso_utc(r[head.index("time")])
        for p, (name, _) in VARIABLES.items():
            v = r[head.index(name)]
            if v in ("", "NaN"):
                continue
            x = float(v)
            lo, hi = PLAUSIBLE[p]
            if lo <= x <= hi:
                out[p].append(Value(t, x, None))
    return out


class Ww3Adapter:
    def __init__(self, store: Store, get_text=lambda url: http.get_text(url, timeout=180)) -> None:
        self.store = store
        self.get_text = get_text

    def fetch(self, server: str, dataset: str, lat: float, lon: float, since: int) -> int:
        """Store the forecast at the point from `since`; returns how many values."""
        data = parse(self.get_text(query(server, dataset, lat, lon, since)))
        site = f"{lat},{lon}"
        return sum(self.store.put_values(SOURCE, site, p, VARIABLES[p][1], vs) for p, vs in data.items() if vs)
