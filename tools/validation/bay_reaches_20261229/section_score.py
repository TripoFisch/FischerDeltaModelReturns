"""Sensitivity to sampling a native point instead of a time-centered face flux."""

import numpy as np, json
from current import data, auxiliary, CASES, HERE, SCR, mt, csv_rows
from meter_recovery import sparse
from meter_pair import compare
from stress_flow import coeff, predict
from meter_ec import digest


def sections(c, r, db, spread):
    p = np.load(SCR / (c + "-gauge-section.npz"))
    record = json.loads((HERE / (c + "-gauge-section.json")).read_bytes())
    assert digest(p["q"]) == record["flow"]
    info = json.loads((HERE / f"{c}-current-check.json").read_bytes())
    t = p["clock"]
    origin = record["issue"]
    i = int(np.searchsorted(t, origin, side="right"))
    assert t[i - 1] == origin
    past = origin + np.arange(-287, 1) * 900
    targets = t[i + 2 :: 3]
    for j, (ch, site) in enumerate(mt.CHANNEL.items()):
        assert p["names"][j] == ch
        sample = p["q"][:, j]
        transfer = p["end"][:, j].astype(float)
        pos = record["sites"][str(ch)][-1]
        archive = db[ch]
        z = np.array([archive.get(int(k), [np.nan])[0] for k in past])
        forecasts = {}
        for key, values, shift in [
            ("solver", transfer @ np.array([1.0 - pos, pos]), 150),
            ("line", sample[:, 0] * (1 - pos) + sample[:, 2] * pos, 0),
            ("point", sample[:, -1], 0),
            ("begin", sample[:, 0], 0),
            ("center", sample[:, 1], 0),
            ("end", sample[:, 2], 0),
        ]:
            stamp = t - shift
            history = np.interp(past, stamp[:i], values[:i])
            y = values[i:]
            if key == "solver":
                with np.load(SCR / f"{c}-current{ch}.npz") as ref:
                    np.testing.assert_array_equal(y, ref["solver"])
            for label, f in [
                ("", None),
                ("fit", coeff(history, z)),
                ("matched", sparse(history, z, 12)),
            ]:
                q = predict(y, f)
                assert 300 * abs((q - y).sum()) < 1.0e-4
                forecasts[key + label] = np.interp(targets, stamp[i:], q)
        auxiliary(c, site, targets, info[str(ch)], archive, forecasts, r)
        spread.append(
            dict(
                case=c,
                site=site,
                points=record["n"][j],
                fraction=pos,
                reach_rms=np.std(sample[i:, 2] - sample[i:, 0]),
                clock_rms=np.std(forecasts["solver"] - forecasts["line"]),
                internal_rms=np.std(forecasts["point"] - forecasts["line"]),
                storage_rms=np.std(transfer[i:, 1] - transfer[i:, 0]),
            )
        )


if __name__ == "__main__":
    r = []
    spread = []
    db = data()
    for c in CASES:
        sections(c, r, db, spread)
    csv_rows("section-differences", spread)
    csv_rows("meter-score-points", r)
    compare("points")
