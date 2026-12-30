"""Turn signed lags into a diagnostic distance/time scale, never a current measurement."""

import json
import sys
from pathlib import Path

from clock_routes import VAL, digest, table

SOURCE = VAL / "salt_clock_reaches_20261230/observed.csv"


def scale(length, minutes):
    if minutes is None or abs(minutes) < 15:
        return None
    return length / (60.0 * minutes)


def analyse(path):
    pairs = json.loads(path.read_bytes())["pairs"]
    out = []
    for r in table(SOURCE):
        if r["label"] not in pairs:
            continue
        length = pairs[r["label"]]["registered_m_path"][0]
        lag = float(r["lag"])
        shift = float(r["shift"]) if r["shift"] else None
        out.append(
            {
                "case": r["case"],
                "pair": r["label"],
                "window": r["band"],
                "stable": r["stable"] == "True",
                "lag": lag,
                "increment_delay": shift,
                "lag_scale_m_s": scale(length, lag) if r["stable"] == "True" else None,
                "increment_scale_m_s": scale(length, shift),
            }
        )
    return {"source": digest(SOURCE), "positions": digest(path), "diagnostics": out}


if __name__ == "__main__":
    print(json.dumps(analyse(Path(sys.argv[1])), indent=1, allow_nan=False))
