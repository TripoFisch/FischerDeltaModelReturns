"""Separate the monitored dock from the city pool without adding storage."""

import json
import math

from support import ROOT


def dimensions():
    data = json.loads((ROOT / "regions/rhine-meuse/tidal.json").read_bytes())
    city = next(p for p in data["pools"] if p["id"] == "city-harbours")
    return city["names"]["Lekhaven"], city["area_m2"], city["bed"]


def layout(network, storage, shape):
    area, city, bed = dimensions()

    def grid(flag):
        cells, faces, j = network(flag)
        # Keep the original river position and sensor elevations. The first
        # off-channel volume represents the station at the harbour mouth.
        grid.parent = j
        return cells, faces, len(cells)

    def add(cells, faces, j, kind):
        # Default equivalent square. Test a four-to-one dock as a sensitivity.
        ratio = 4 if shape == "long" else 1
        parts = 2 if shape == "long" else 1
        width = math.sqrt(area / ratio)
        length = area / width / parts
        a = grid.parent
        assert j == len(cells)
        for i in range(parts):
            k = len(cells)
            f = len(faces)
            cells.append(
                (
                    [bed, 0.0, 5.0],
                    [width] * 3,
                    [width, width - 2 * bed, width + 2 * (5 - bed)],
                    length,
                )
            )
            faces.append(
                (
                    a,
                    k,
                    (cells[a][-1] + length) / 2,
                    0.0,
                    f - 1 if i else -1,
                    f + 1 if i + 1 < parts else -1,
                )
            )
            a = k
        start = len(cells)
        original = storage(cells, faces, grid.parent, kind)
        old = math.sqrt(city)
        resized = (city - area) / old
        touched = 0
        for k in range(start, len(cells)):
            z, w, perim, dx = cells[k]
            if abs(w[0] - old) < 1e-7:
                cells[k] = z, [resized] * 3, [x - old + resized for x in perim], dx
                touched += dx * old
        assert abs(touched - city) < 1.0e-6
        assert abs(sum(c[1][0] * c[3] for c in cells[j:]) - original) < 1.0e-6
        return original

    return grid, add
