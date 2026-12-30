"""Pair the registered CDEC channel list with water thermometer measurements."""

import json
import os
from contextlib import closing
from pathlib import Path

import numpy as np
import shapely as sh
from chainage import UTM, points
from density import ARCHIVE, KEYS, SITES, THERMAL, connect, digest, get
from pondsites import stations

ROOT = Path(__file__).resolve().parent
BANDS = {
    "all": (0, 336),
    "hour_one": (0, 1),
    "day_one": (0, 24),
    "days_2_7": (24, 168),
    "days_8_14": (168, 336),
}


def expanded(folder, day, meta):
    outputs = {}
    certified = {}
    cols = None
    for name in ("control", "pondflux"):
        path = folder / "expanded" / name
        info = json.loads((path / (day + "-capture.json")).read_bytes())
        original = (
            meta["restored"]["array"]
            if name == "control"
            else meta["ledgers"]["pondflux"]["hash"]
        )
        assert info["original"] == original == digest(path / (day + "-C.npz"))
        assert info["water"] == meta["water"] and info["issue"] == meta["issue"]
        filename = path / (day + "-extended.npz")
        assert digest(filename) == info["extended"]
        certified[name] = {k: info.pop(k) for k in ("original", "extended")}
        if cols is None:
            cols = info
        assert cols == info
        end = int(4 * meta["supported_h"])
        times = meta["issue"] + np.arange(1, end + 1) * 900
        with np.load(filename) as data:
            np.testing.assert_array_equal(data["times"][:end], times)
            outputs[name] = data["temperatures"][:end]
            assert outputs[name].shape == (len(times), len(cols["names"]) + 2)
    return cols, times, outputs, certified


def scores(y, fields):
    if not len(y):
        return None
    result = {"n": len(y), "rmse": {}, "bias": {}}
    for name, x in fields.items():
        err = x - y
        result["rmse"][name] = float(np.sqrt(np.mean(err**2)))
        result["bias"][name] = float(np.mean(err))
    return result


def matched(db, site, issue, times):
    assert times[0] == issue + 900 and np.all(np.diff(times) == 900)
    before, bmeta = get(db, site, THERMAL, issue - 4 * 3600, issue)
    after, ameta = get(db, site, THERMAL, times[0], times[-1])
    which = np.flatnonzero(np.isin(times, list(after)))
    y = np.array([after[times[i]] for i in which])
    days = len(set((times[which] // 86400).tolist()))
    lag = issue - max(before) if before else None
    checks = {"lag_s": lag, "prior": bmeta, "after": ameta, "n": len(y), "days": days}
    if lag is None or len(y) < 168 or days < 7:
        return checks, None
    assert 0 <= lag <= 14400
    return checks, (which, y, np.full_like(y, before[max(before)]))


def assess(cols, lines, direct):
    result = {}
    for i, site in enumerate(cols["names"]):
        code = cols["channel_ids"][i]
        pos = cols["position_m"][i]
        length = cols["length_m"][i]
        coords = direct.get(("cdec", site), set())
        gaps = [
            float(sh.Point(*UTM(*p)).distance(lines[code]))
            for p in coords
            if code in lines
        ]
        gap = max(gaps) if gaps else None
        result[site] = {
            "channel": code,
            "coordinates": len(coords),
            "gap_m": gap,
            "position_m": pos,
            "length_m": length,
            "original": site in SITES,
            "eligible": bool(
                code
                and 0 <= pos <= length
                and gap is not None
                and gap <= 500
                and site not in SITES
            ),
        }
    return result


def run():
    source = Path(os.environ["REF"])
    assert digest(source) == ARCHIVE
    u = Path(os.environ["U"])
    shape = Path(os.environ["OPTICS_MAP"])
    lines, _ = points(shape)
    direct, _ = stations()
    prior = json.loads((ROOT / "pondflux-levels.json").read_bytes())["issues"]
    out = {"details": None, "archive": ARCHIVE, "shape": digest(shape), "issues": {}}
    with closing(connect(source)) as db:
        for day in KEYS:
            meta = prior[day]["meta"]
            cols, times, outputs, certified = expanded(u, day, meta)
            info = assess(cols, lines, direct)
            if out["details"] is None:
                out["details"] = info
            assert out["details"] == info
            cases = {}
            for i, site in enumerate(cols["names"]):
                if site in SITES:
                    continue
                checks, arrays = matched(db, site, meta["issue"], times)
                cases[site] = checks
                if arrays is None:
                    continue
                ix, y, held = arrays
                fields = {k: v[ix, i] for k, v in outputs.items()}
                fields["hold"] = held
                lead = (times[ix] - meta["issue"]) / 3600
                bands = {}
                for k, (lo, hi) in BANDS.items():
                    keep = (lo < lead) & (lead <= hi)
                    bands[k] = scores(
                        y[keep], {key: val[keep] for key, val in fields.items()}
                    )
                checks["bands"] = bands
            out["issues"][day] = {
                "issue": meta["issue"],
                "certified": certified,
                "stations": cases,
            }
    (u / "pondchannels.json").write_text(
        json.dumps(out, allow_nan=False, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    run()
