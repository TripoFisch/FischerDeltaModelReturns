"""Second-pass clock, eligibility and score checks on the source messages.

No remote requests, replacement cycles or issue-time weather analyses are
permitted. Keep a direct trace of the most recent measured row at each site.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import numpy as np
from support_strait import civil, dump, number, timestamp

from archive_shelf import BAR, DAYS, LEADS, LEVELS, ST, WX, H, sha
from ofs_station import catalog, unpack
from ofs_subset import HOME
from shelf_forecast import heights
from shelf_scores import targets
from shelf_support import decode, read

CUTS = (1, 2, 5)
WB = 72


def earlier(records, now, hours, gap):
    end = now - gap * H
    return {t: v for t, v in records.items() if end - hours * H < t <= end}


def gauge_rows():
    out = {}
    for s in LEVELS:
        rows = {}
        for key in ("training", "later"):
            for r in read(s + "-" + key)["data"]:
                value = number(r["v"])
                if np.isfinite(value) and r["f"] == "0,0":
                    rows[timestamp(r["t"])] = value
        out[s] = rows
    return out


def grib(day, now, fields):
    latest = []
    total = []
    inputs = []
    for i, h in enumerate(LEADS):
        name = f"{day}-{h}"
        metadata = []
        line = None
        for suffix in ("idx", "p"):
            item = name + "-" + suffix
            msg = json.loads((WX / (item + ".stamp")).read_bytes())
            raw = (WX / item).read_bytes()
            assert msg["sha256"] == sha(raw) and msg["last_modified"] <= now
            if suffix == "idx":
                (line,) = [
                    line
                    for line in raw.decode("ascii").splitlines()
                    if ":PRMSL:mean sea level:" in line
                ]
                assert f"d={day}00:" in line
            metadata.append(msg["last_modified"])
        values, time = decode(day, h, [(-123.0, 38.0)])
        assert time == max(metadata)
        np.testing.assert_equal(fields[i, 0], values[0])
        latest.append(time)
        total.extend(metadata)
        inputs.append(
            {
                "lead": h,
                "pressure_index": line,
                "index_modified": civil(metadata[0]),
                "field_modified": civil(metadata[1]),
                "valid": civil(timestamp(day) + h * H),
            }
        )
    assert len(latest) == 30 and len(total) == 60
    return {
        "initialized": civil(timestamp(day)),
        "last_modified": civil(max(total)),
        "headroom_s": int(now - max(total)),
        "records": inputs,
    }


def cycle(day, now):
    record = json.loads(Path("ncei.json").read_bytes())["cycles"][day]
    identity = catalog(day)
    assert record["path"] == identity and identity.endswith(day + ".t09z.nc")
    issue = dt.datetime.strptime(
        record["source_history"], "model started at: %d/%m/%Y   %H:%M"
    )
    assert issue.strftime("%Y%m%d") == day
    _names, _coords, clock, z = unpack(
        (HOME / ("tds-" + day + "-water")).read_bytes(), identity
    )
    seconds = timestamp("20130101") + clock * 86400
    error = seconds - (now + H * np.arange(49))
    assert np.all(abs(error) <= np.spacing(clock.astype("f4")) * 43200 + 0.01)
    np.testing.assert_allclose(
        z, np.load(ST / "ofs.npz")["zeta"][DAYS.index(day)], rtol=0, atol=0
    )
    return {
        "cycle": civil(now),
        "history": record["source_history"],
        "time_offsets_s": error.tolist(),
        "first_target": civil(now + H),
        "last_target": civil(now + 48 * H),
    }


def checks(src):
    all_clocks = {}
    study = json.loads(Path("fit.json").read_bytes())
    gauge = gauge_rows()
    for i, d in enumerate(DAYS):
        now = timestamp(d) + 9 * H
        assert src["origin"][i] == now
        air = {
            timestamp(row["t"]): 100 * number(row["v"])
            for row in read(d + "-" + BAR[0])["data"]
            if row["f"] == "0,0,0" and np.isfinite(number(row["v"]))
        }
        audit = {"forcing": grib(d, now, src["press"][i]), "archive": cycle(d, now)}
        for gap in CUTS:
            prior = earlier(air, now, WB, gap)
            hours = []
            for h in range(WB + gap - 1, gap - 1, -1):
                samples = [
                    p for t, p in prior.items() if now - (h + 1) * H < t <= now - h * H
                ]
                hours.append(np.mean(samples) if len(samples) >= 8 else np.nan)
            p = src["prior"][i, 5 - gap : 5 - gap + WB, 0]
            np.testing.assert_allclose(hours, p, atol=1e-9, rtol=0)
            assert np.isfinite(p).sum() >= 58 and max(prior) <= now - H * gap
            row = {
                "air": {
                    "samples": len(prior),
                    "valid_h": int(np.isfinite(p).sum()),
                    "last": civil(max(prior)),
                },
                "water": {},
            }
            with np.load(ST / f"forecast-{gap}.npz") as f:
                for j, s in enumerate(LEVELS):
                    z = gauge[s]
                    m = [len(earlier(z, now, h, gap)) for h in (59 * 24, 72, 25)]
                    ready = m[0] >= 0.85 * 59 * 24 and m[1] >= 58 and m[2] >= 20
                    assert ready == study[str(gap)][d]["ready"][j]
                    history = earlier(z, now, WB, gap)
                    last = max(history) if ready else None
                    if ready:
                        assert last <= now - gap * H
                        assert (now - last) // H == study[str(gap)][d][
                            "latest_age_hours"
                        ][j]
                        assert (
                            f["hold"][i, 0, j] == f["hold"][i, -1, j] == history[last]
                        )
                        assert last == now - gap * H
                    else:
                        assert np.isnan(f["weighted"][i, :, j]).all()
                    targets = sum(now < t <= now + 48 * H for t in z)
                    row["water"][s] = {
                        "last": civil(last) if ready else None,
                        "history": m,
                        "target_h": targets,
                    }
            audit[str(gap)] = row
        all_clocks[d] = audit
    return all_clocks


def arm(src, gap):
    with np.load(ST / f"forecast-{gap}.npz") as f:
        pred = {
            k: f[k][:, :48, :7]
            for k in (
                "hold",
                "control",
                "weighted",
                "slow",
                "published",
                "published_weighted",
            )
        }
    strict = pred["control"].copy()
    for i, d in enumerate(DAYS):
        origin = src["prior"][i, 5 - gap : 5 - gap + WB, 0]
        observed = origin[np.isfinite(origin)]
        field = src["press"][i, :, 0]
        future = np.arange(10, 346)
        correction = heights(
            np.interp(future, LEADS, field), observed.mean(), observed[-1]
        )
        np.testing.assert_allclose(
            pred["control"][i] + correction["weighted"][:48, None],
            pred["weighted"][i],
            atol=1e-12,
            rtol=0,
        )
        # For valid GEFS hours 10 and 11, extend the issued hour-12 forecast
        # backwards rather than referring to the initial field at hour zero.
        later = np.interp(future, LEADS[1:], field[1:])
        np.testing.assert_array_equal(later[2:], np.interp(future, LEADS, field)[2:])
        strict[i] += heights(later, observed.mean(), observed[-1])["weighted"][
            :48, None
        ]
    pred["without_initial"] = strict
    pred["sfbofs"] = np.load(ST / "ofs.npz")["zeta"][:, 1:]
    return pred


def score(y, pred, start=0, stop=48):
    ok = np.isfinite(y)
    for v in pred.values():
        ok &= np.isfinite(v)
    ok[:, :start] = False
    ok[:, stop:] = False
    ok &= (ok.sum(1) >= 5 * (stop - start) / 6)[:, None]
    counts = ok.sum(1)
    assert np.all((counts > 0).sum(0) >= 4)
    result = {
        "pairs": int(ok.sum()),
        "accepted": int((counts > 0).sum()),
        "hours": counts.tolist(),
        "shape": {},
        "absolute": {},
    }
    strict = np.array([s not in ("9414750", "9414523") for s in LEVELS])
    for key, v in pred.items():
        errors = np.where(ok, v - y, np.nan)
        if key != "sfbofs":
            result["absolute"][key] = float(
                np.sqrt(np.nanmean(errors**2, (0, 1))).mean()
            )

        # Compute the two datum means separately using the same mask.
        def center(m):
            return (
                m
                - np.where(ok, m, 0.0).sum(1)[:, None, :]
                / np.maximum(1, counts)[:, None, :]
            )

        residual = np.where(ok, center(v) - center(y), np.nan)
        rms = np.sqrt(np.nanmean(residual**2, (0, 1)))
        result["shape"][key] = {
            "rmse_m": rms.tolist(),
            "equal_m": float(rms.mean()),
            "without_alameda_and_redwood_m": float(rms[strict].mean()),
        }
    return result


def main():
    src = dict(np.load(ST / "inputs.npz"))
    y = targets(src)[:, :48, :7]
    ledger = checks(src)
    older = json.loads(Path("sfbofs.json").read_bytes())
    output = {"audit": ledger}
    for gap, code in zip(CUTS, ("primary", "two", "early")):
        pred = arm(src, gap)
        trial = {
            tag: score(y, pred, a, b)
            for tag, a, b in (("all", 0, 48), ("day1", 0, 24), ("day2", 24, 48))
        }
        reference = older[code]["all"]
        assert reference["hours"] == trial["all"]["hours"]
        for key in ("control", "published", "published_weighted", "sfbofs", "weighted"):
            np.testing.assert_allclose(
                reference["models"][key]["rmse_m"],
                trial["all"]["shape"][key]["rmse_m"],
                rtol=0,
                atol=1e-12,
            )
        output[str(gap)] = trial
        print(
            gap,
            trial["all"]["pairs"],
            trial["all"]["accepted"],
            {k: round(100 * v["equal_m"], 3) for k, v in trial["all"]["shape"].items()},
        )
    dump("cycle-clocks", output)


if __name__ == "__main__":
    main()
