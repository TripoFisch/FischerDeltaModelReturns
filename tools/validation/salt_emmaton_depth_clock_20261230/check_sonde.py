"""What the archived Emmaton daily reports can and cannot identify."""

import csv
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from clock_phase import pairs
from freeze_shape import OLD, controls, digest, read
from front import CASES

VAL = Path(__file__).resolve().parent.parent
BASE = VAL.parents[1]
EARLY = VAL / "bay_hybrid_20261228"
DCK = VAL / "bay_decker_20261229"
TIMING = VAL / "salt_clock_reaches_20261230"
GEO = VAL / "salt_emmaton_geography_20261230"
FILES = [
    EARLY / "sonde-identity.json",
    EARLY / "sonde.py",
    DCK / "clocks.json",
    DCK / "field.md",
    DCK / "clock.md",
    GEO / "positions.json",
    TIMING / "observed.csv",
    TIMING / "site.csv",
    BASE / "python/fdmr_adapters/cdec.py",
    BASE / "python/fdmr_adapters/units.py",
]
PACIFIC = ZoneInfo("America/Los_Angeles")


def interval(ts, values, day, utc_hour):
    start = (
        datetime.fromisoformat("2026-" + day)
        .replace(tzinfo=UTC, hour=utc_hour)
        .timestamp()
    )
    rows = (ts > start) & (ts <= start + 86400)
    x = values[rows]
    if len(x) != 96 or not np.isfinite(x).all():
        return None
    return np.array([x.min(), x.mean(), x.max()])


def compare(day, t, y, stored, old):
    results = {}
    for hour in (7, 8):
        card = stored[f"{hour}-end"][day]
        assert card["upper"] == old[day]["top"] and card["lower"] == old[day]["bottom"]
        stats = interval(t, y, day, hour)
        assert stats is not None and card["n"] == 96
        np.testing.assert_allclose(stats, card["station"], rtol=0, atol=1.0e-6)
        results[hour] = {
            key: (stats - np.asarray(card[key])).tolist() for key in ("upper", "lower")
        }
    return results


def run():
    pins = json.loads(Path(__file__).with_name("sources.json").read_bytes())
    assert pins == {str(p.relative_to(BASE)): digest(p) for p in FILES}
    stored = json.loads((DCK / "clocks.json").read_bytes())
    earlier = json.loads((EARLY / "sonde-identity.json").read_bytes())["7"]
    pos = json.loads((GEO / "positions.json").read_bytes())["stations"]
    idx = controls()[0]
    j, k = [idx["stations"].index(n) for n in ("SSI", "EMM")]
    with (TIMING / "observed.csv").open() as f:
        previous = {
            (r["case"], r["band"]): r
            for r in csv.DictReader(f)
            if r["label"] == "SSI-EMM"
        }
    data = {
        "days": {},
        "windows": [],
        "events": {n: pos[n]["metadata"] for n in ("SSI", "EMM")},
    }
    for c in CASES:
        r = idx["cases"][c]
        obs = read(OLD / "proof" / (c + "-match.npz"), r["target"])
        t = obs["t"]
        assert t[0] == r["issue"] + 900 and np.all(np.diff(t) == 900)
        local = [
            datetime.fromtimestamp(int(v), PACIFIC).utcoffset().total_seconds() / 3600
            for v in t
        ]
        assert min(local) == max(local) and local[0] in (-7, -8)
        for day in earlier:
            noon = (
                datetime.fromisoformat("2026-" + day)
                .replace(hour=12, tzinfo=UTC)
                .timestamp()
            )
            if t[0] <= noon <= t[-1]:
                assert day not in data["days"]
                data["days"][day] = compare(day, t, obs["y"][:, k], stored, earlier)
        for band, s in (("five", slice(0, 480)), ("later", slice(480, None))):
            dual = obs["y"][s, [j, k]]
            estimates = pairs(dual)
            summary = {
                "case": c,
                "band": band,
                "civil_offset": local[0],
                "slots": len(dual),
                "joint": int(np.isfinite(dual).all(1).sum()),
                "ssi": int(np.isfinite(dual[:, 0]).sum()),
                "emm": int(np.isfinite(dual[:, 1]).sum()),
                "upper_lower_quarters": 0,
                "eligible": bool(estimates),
            }
            assert bool(estimates) == ((c, band) in previous)
            if estimates:
                calc = estimates[0]
                prior = previous[c, band]
                assert (
                    abs(calc["lag"] - float(prior["lag"])) < 1.0e-6
                    and str(calc["stable"]) == prior["stable"]
                )
                summary.update(calc)
            data["windows"].append(summary)
    assert len(data["days"]) == 6
    return data


if __name__ == "__main__":
    if sys.argv[1] == "sources":
        print(
            json.dumps({str(p.relative_to(BASE)): digest(p) for p in FILES}, indent=1)
        )
    elif sys.argv[1] == "check":
        print(json.dumps(run(), indent=1, allow_nan=False))
    else:
        raise ValueError("choose sources or check")
