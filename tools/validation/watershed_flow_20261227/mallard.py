"""Conservative single-store screening on archived hourly marsh trajectories."""

import csv
import datetime as dt
import gzip
import hashlib
import io
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
S = HERE.parent / "scorecard_20261225" / "thirtyfirst"

from fdmr_plugins.salinity import from_conductance

EC = "381142122015801"


def exchange(incoming, prior):
    # Integrate dB/dt = (inflow / storage) (C - B) for each constant hourly packet.
    # Account for all the salt leaving during the step, including the bypass.
    vol = 1 / 3
    bank = prior
    out = []
    peak = 0.0
    for c in incoming:
        change = -np.expm1(-vol / 2) * (c - bank)
        new = bank + change
        effluent = c - change / vol
        residual = vol * (effluent - c) + new - bank
        peak = max(peak, abs(residual) / max(1, bank + vol * c))
        assert min(effluent, new) >= 0
        out.append(effluent)
        bank = new
    assert peak < 1e-10
    return np.array(out), peak


def trajectory():
    assert np.array_equal(exchange([100] * 36, 100)[0], np.full(36, 100.0))
    data = defaultdict(list)
    for r in csv.DictReader((HERE / "hourly.csv").read_text().splitlines()):
        data[r["case"], int(r["day"])].append(
            [
                float(r[k])
                for k in ("lead", "prior_mean", "model_mean", "ec489", "ec490")
            ]
        )
    lookup = {}
    residual = 0.0
    for key, values in data.items():
        lead, prior, initial, ec, second = np.array(values).T
        assert np.array_equal(lead, np.arange(1, len(lead) + 1))
        assert np.ptp(prior) == 0 and np.ptp(initial) == 0 and np.isfinite(ec).all()
        trial, error = exchange(ec, prior[0])
        residual = max(residual, error)
        lookup[key] = {
            EC: (ec, trial),
            "FFFC1": (from_conductance(ec), from_conductance(trial)),
            "RYEC1": (from_conductance(second), from_conductance(second)),
        }
    return lookup, residual


def measures(pairs):
    a = np.array(pairs)
    issue, lead, reading, y, base, trial, dsm, hold = a.T
    assert np.isfinite(a[:, :6]).all()
    matched = np.isfinite(hold)
    # A six-hour difference approximates the change across half a tidal period.
    index = {(row[0], row[1]): i for i, row in enumerate(a)}
    assert len(index) == len(a)
    ix = [
        (i, index[t, h - 6])
        for i, (t, h) in enumerate(a[:, :2])
        if (t, h - 6) in index and reading[i] - reading[index[t, h - 6]] == 21600
    ]
    result = {
        "n": len(y),
        "distinct": len(set(reading)),
        "offset_pairs": int((reading != issue + 3600 * lead).sum()),
        "hold_n": int(matched.sum()),
        "six_h_n": len(ix),
    }

    def rms(v):
        return float(np.mean(v**2) ** 0.5) if len(v) else None

    for name, v in [
        ("observed", y),
        ("base", base),
        ("trial", trial),
        ("dsm2", dsm),
        ("hold", hold),
    ]:
        err = v - y
        valid = np.isfinite(err)
        rec = {"hold_subset_rmse": rms(err[matched])}
        if valid.any():
            rec.update(
                bias=err[valid].mean(), rmse=rms(err[valid]), mean=v[valid].mean()
            )
        if ix and name != "hold":
            i, j = np.array(ix).T
            rec.update(six_h_change=rms(v[i] - v[j]), six_h_error=rms(err[i] - err[j]))
        result[name] = rec
    result["ratio"] = result["trial"]["rmse"] / result["base"]["rmse"]
    return result


def hydraulics():
    w = np.genfromtxt(HERE / "hydraulics.csv", delimiter=",", names=True)
    output = {}
    for lo, hi in ((5, 10), (11, 14), (20, 22), (23, 25)):
        r = w[(w["day"] >= lo) & (w["day"] <= hi)]
        assert len(np.unique(r["time"])) == len(r)
        q = (r["up_q"] + r["down_q"]) / 2
        y = r["observed_q"]
        output[f"{lo}-{hi}"] = {
            "n": len(q),
            "missing": (hi - lo + 1) * 96 - len(q),
            "model_q_sd": q.std(),
            "measured_q_sd": y.std(),
            "model_abs_q": np.abs(q).mean(),
            "observed_abs_q": np.abs(y).mean(),
            "signed_corr": np.corrcoef(q, y)[0, 1],
            "volume_m3": r["volume"].mean(),
            "turnover_h": r["volume"].mean() / np.abs(q).mean() / 3600,
        }
    return output


def evaluate():
    lookup, closure = trajectory()
    raw = gzip.decompress((S / "matched.csv.gz").read_bytes())
    assert (
        hashlib.sha256(raw).hexdigest()
        == json.loads((S / "inventory.json").read_bytes())["matched_csv_sha256"]
    )
    full = defaultdict(list)
    bands = defaultdict(list)
    starts = defaultdict(list)
    n = 0
    for r in csv.DictReader(io.StringIO(raw.decode())):
        n += 1
        g, s, t, h = r["start"], r["station"], int(r["issue"]), int(r["lead"])
        if s not in (EC, "FFFC1", "RYEC1"):
            continue
        reading = int(r["reading"])
        assert (
            abs(reading - t - 3600 * h) <= 1800
            and min(reading, t + 3600 * h) > int(r["published"])
            and 6 <= h <= 119
        )
        d = dt.datetime.fromtimestamp(t, dt.UTC).day
        if g == "recent":
            d = {1798262100: 26, 1798290900: 27, 1798301700: 28, 1798312500: 29}[t]
        key = (g + ("02" if d < 15 else "20") if g in ("first", "late") else g, d)
        base, trial = lookup[key][s]
        assert abs(base[h - 1] - float(r["promoted"])) < 1e-7, (key, h, s)
        pair = (
            t,
            h,
            reading,
            float(r["observed"]),
            base[h - 1],
            trial[h - 1],
            float(r["dsm2"]),
            float(r["last"] or "nan"),
        )
        full[g, s].append(pair)
        bands[g, s, "6-23" if h < 24 else "24-47" if h < 48 else "48-119"].append(pair)
        starts[g, s, t].append(pair)
    assert n == 78448
    groups = {f"{g}/{s}": measures(pairs) for (g, s), pairs in full.items()}
    leads = {
        f"{g}/{s}/{band}": measures(pairs) for (g, s, band), pairs in bands.items()
    }
    individual = {
        f"{g}/{s}/{t}": measures(pairs) for (g, s, t), pairs in starts.items()
    }
    passed = all(
        r["ratio"] < 1
        for k, r in groups.items()
        if k.endswith("/" + EC) and not k.startswith("recent/")
    ) and all(r["ratio"] <= 1.05 for r in [*groups.values(), *leads.values()])
    return {
        "n": n,
        "peak_relative_residual": closure,
        "pass_screen": bool(passed),
        "hydraulics": hydraulics(),
        "groups": groups,
        "bands": leads,
        "starts": individual,
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, allow_nan=False))
