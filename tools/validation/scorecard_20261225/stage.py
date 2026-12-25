"""Blocked comparisons of tidal hydraulics. The later fortnight is never used to select n."""

import json
import sys
from functools import lru_cache

import numpy as np
import tomllib
from fdmr_plugins import open_network
from support import DATA, ROOT, records, save, stamp, stats, utc

COL = {"9439040": "asto", "9440569": "skam", "9440357": "temc", "9439201": "sthe"}
PS = ["9447130", "9446484", "9445958"]
DATES = {"earlier": stamp("2026-11-24"), "later": stamp("2026-12-11")}
DAY = 86400


def interpolate(points, times, max_gap=1800):
    if len(points) < 2:
        return np.full(len(times), np.nan)
    t, v = np.array(points).T
    pos = np.searchsorted(t, times).clip(1, len(t) - 1)
    valid = (t[pos] - t[pos - 1] <= max_gap) | (t[pos] == times) | (t[pos - 1] == times)
    return np.where(valid, np.interp(times, t, v, left=np.nan, right=np.nan), np.nan)


@lru_cache(None)
def source_data(source, sid, q, start, end):
    observations = records(
        source, sid, q, start, end, "m3/s" if q.startswith("discharge") else "m"
    )
    series = {t: x for t, x, _ in observations}
    if start < stamp("2026-12-08"):
        cfg = tomllib.loads((ROOT / "regions/puget-sound/region.toml").read_text())
        offset = next(
            (n.get("datum_offset_m", 0) for n in cfg["stations"] if n["site"] == sid), 0
        )
        ident = "msl" if offset else "water_level"
        if source == "noaa-tides":
            f = DATA / "more" / f"{ident}{sid}_20261122.json"
            if f.exists():
                for item in json.loads(f.read_bytes())["data"]:
                    if item["v"] and start <= (t := stamp(item["t"])) < end:
                        series.setdefault(t, float(item["v"]) + offset)
    if source == "usgs":
        for f in (
            DATA / "more" / f"fallq{sid}.json",
            DATA / "more" / f"check{sid}.json",
        ):
            if f.exists():
                for item in json.loads(f.read_bytes())["features"]:
                    p = item["properties"]
                    if p["unit_of_measure"] != "ft^3/s":
                        raise ValueError("unknown discharge unit")
                    if (
                        p["value"] is not None
                        and start <= (t := stamp(p["time"])) < end
                    ):
                        series.setdefault(t, 0.028316846592 * float(p["value"]))
    return sorted(series.items())


def build(region, window, n, limited=(), *, days=14):
    start = DATES[window]
    stop = start + days * DAY
    input_info = {}

    def forcing(src, sid, q, a, b):
        if q not in ("discharge", "water_level"):
            return []
        pts = source_data(src, sid, q, a, b)
        if not pts:
            raise ValueError((src, sid, q, "no data"))
        t, v = np.asarray(pts).T
        grid = np.arange(start - 2 * DAY, stop + 1, 300)
        gap = np.diff(t[(t >= grid[0]) & (t <= grid[-1])])
        input_info[sid] = dict(
            max_internal_gap_h=round(max(gap, default=0) / 3600, 2),
            start_hold_h=max(0.0, (t[0] - grid[0]) / 3600),
            end_hold_h=max(0.0, (grid[-1] - t[-1]) / 3600),
        )
        return list(zip(grid, np.interp(grid, t, v)))

    drive = open_network.drive(
        ROOT / "regions" / region,
        "tidal",
        forcing,
        start - 2 * DAY,
        (days + 2) * 288,
        manning=n,
    )
    if limited:
        for i, name in enumerate(drive.net.channel_ids):
            if name not in limited:
                a, b, length, _, s = drive.net.channels[i]
                drive.net.channels[i] = (a, b, length, 0.025, s)
    return drive, input_info


def compare(region, window, n, *, limited=(), errors=None):
    start = DATES[window]
    stop = start + 14 * DAY
    drive, input_info = build(region, window, n, limited)
    result = open_network.simulate(drive, every=3)
    after = (result["times"] >= start) & (result["times"] < stop)
    times = result["times"][after]
    scores = {}
    for sid in COL if region == "columbia" else PS:
        obs = interpolate(
            source_data("noaa-tides", sid, "water_level", start - 3600, stop + 3600),
            times,
        )
        model = result["stations"][sid][after]
        if region == "columbia":
            comp = interpolate(
                source_data(
                    "noaa-ofs-stations",
                    "sscofs:" + COL[sid],
                    "water_level",
                    start - 3600,
                    stop + 3600,
                ),
                times,
            )
        else:
            comp = interpolate(
                source_data(
                    "noaa-tides", "9444900", "water_level", start - 3600, stop + 3600
                ),
                times,
            )
        good = np.isfinite(obs + comp + model)
        if good.sum() < 0.85 * len(times):
            raise ValueError((sid, "insufficient coverage", good.sum()))

        def assess(x):
            sc = stats(obs[good], x[good])
            a = (times[good] - start) * 2 * np.pi / (12.4206012 * 3600)
            matrix = np.column_stack([np.ones(len(a)), np.sin(a), np.cos(a)])

            def amp(y):
                _, s, c = np.linalg.lstsq(matrix, y[good], rcond=None)[0]
                return c + 1j * s

            gain = amp(x) / amp(obs)
            return dict(
                sc,
                m2_amplitude_ratio=abs(gain),
                m2_lag_min=np.angle(gain) * 12.4206012 * 60 / (2 * np.pi),
            )

        scores[sid] = {"model": assess(model), "reference": assess(comp)}
        if errors is not None:
            errors[sid] = np.where(good[None, :], np.array([model, comp]) - obs, np.nan)
    out = dict(
        start=utc(start),
        n=n,
        scores=scores,
        inputs=input_info,
        reference="SSCOFS archive"
        if region == "columbia"
        else "Port Townsend observed boundary",
        median_m=float(np.median([s["model"]["centered"] for s in scores.values()])),
        reference_m=float(
            np.median([s["reference"]["centered"] for s in scores.values()])
        ),
    )
    if region == "puget-sound":

        def net(c, side):
            return result["end_q"][after, drive.net.channel_ids.index(c), side]

        north, south = net("deception-pass", 0), net("saratoga-north", 0)
        inflow = net("skagit-north-fork", 1) + net("skagit-south-fork", 1)
        out["skagit"] = {
            "deception_m3s": north.mean(),
            "saratoga_m3s": south.mean(),
            "inflow_m3s": inflow.mean(),
            "north_net_fraction": north.sum() / (north + south).sum(),
        }
    print(
        region,
        window,
        n,
        round(out["median_m"], 4),
        round(out["reference_m"], 4),
        [round(d["model"]["centered"], 4) for d in scores.values()],
        flush=True,
    )
    return out


def intervals(region):
    # Resample whole days jointly across stations and alternatives.
    base, trial = (0.026, 0.020) if region == "columbia" else (0.025, 0.031)
    ref, alt = {}, {}
    a = compare(region, "later", base, errors=ref)
    b = compare(region, "later", trial, errors=alt)
    rng = np.random.default_rng(25)
    errs = np.stack([[ref[s][0], alt[s][0], ref[s][1]] for s in ref])
    assert np.array_equal(np.isfinite(errs[:, 0]), np.isfinite(errs[:, 1]))
    boot = []
    for _ in range(2000):
        days = rng.integers(0, 14, 14)
        sample = errs.reshape(len(ref), 3, 14, 96)[:, :, days, :]
        med = np.median(np.nanstd(sample, axis=(2, 3)), axis=0)
        boot.append([med[1] - med[0], med[1] - med[2]])
    results = dict(
        baseline=a,
        trial=b,
        percentiles=[0.025, 0.5, 0.975],
        delta_m_vs_baseline_then_control=np.quantile(boot, [0.025, 0.5, 0.975], axis=0),
    )
    if region == "puget-sound":
        for key, limited in [
            ("admiralty", ["admiralty-entrance", "admiralty-to-main"]),
            (
                "main",
                [
                    "main-basin-north",
                    "main-basin-central",
                    "rich-passage",
                    "tacoma-narrows",
                ],
            ),
            (
                "passages",
                ["admiralty-entrance", "admiralty-to-main", "possession-to-main"],
            ),
        ]:
            results[key] = dict(
                compare(region, "later", trial, limited=limited), limited=limited
            )
    save(region + "_paired", results)


def main(region):
    ref = 0.026 if region == "columbia" else 0.025
    early = [compare(region, "earlier", n) for n in (ref, 0.020, 0.023, 0.028, 0.031)]
    pick = min(early, key=lambda a: a["median_m"])
    late = [compare(region, "later", n) for n in dict.fromkeys([ref, pick["n"]])]
    save(region, dict(early=early, selection=pick["n"], later=late))


if __name__ == "__main__":
    if sys.argv[1] == "paired":
        for region in ("columbia", "puget-sound"):
            intervals(region)
    else:
        main(sys.argv[1])
