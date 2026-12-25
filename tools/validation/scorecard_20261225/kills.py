"""Test ADCP observation operators at the current channel sections."""

import json

import numpy as np
from fdmr_plugins import open_network
from stage import interpolate, source_data
from support import DATA, ROOT, experiment, save, stamp, stats

REG = ROOT / "regions/ny-harbor"
SITES = {
    "n06010": ("kill-van-kull", 7, 4, 6.55, 75.0),
    "n07010": ("newark-bay-south", 1, 2, 4.60, 200.0),
}


def sample(early, *, window=None, source=source_data, current_dir=None):
    b = experiment(105)
    b.c96.CACHE_DIR = DATA / "cache/c96"
    start, end = ("2026-11-21", "2026-12-07") if early else ("2026-12-09", "2026-12-25")
    if window:
        start, end = window
    a, e = stamp(start), stamp(end)

    def forcing(src, site, q, t0, t1):
        if q not in ("water_level", "discharge"):
            return []
        if early:
            rows = (
                b.c96.fetch_noaa_coops(site, q, start, end, datum="NAVD")
                if q == "water_level"
                else b.c96.fetch_usgs_series(site, "00060", start, end)
            )
        else:
            rows = source(src, site, q, t0, t1)
        if not rows:
            raise ValueError((site, q))
        return b.c96.densify_for_drive(rows, t0, t1, q, 0.0)

    d = open_network.drive(REG, "tidal", forcing, a, (e - a) // 300)
    sections = open_network.load(REG, "tidal")[1]["channels"]
    sv = open_network.solver(d)
    times = np.arange(a + 300, e + 1, 300)
    work = {}
    for sid, (name, old, bin_no, depth, ebb) in SITES.items():
        path = DATA / "more" / f"current{sid}_{start.replace('-', '')}.json"
        if current_dir:
            path = current_dir / f"{sid}.json"
        raw = json.loads(path.read_bytes())
        meta = raw["metadata"]
        site = dict(site=sid, lat=float(meta["lat"]), lon=float(meta["lon"]))
        i = d.net.channel_ids.index(name)
        _, j = open_network.place([sections[i]], site)
        nearest, k = open_network.place(sections, site)
        obs = [
            (
                stamp(v["t"]),
                float(v["s"]) * 0.01 * np.cos(np.radians(float(v["d"]) - ebb)),
            )
            for v in raw["data"]
            if v["s"] and v["d"] and int(v["b"]) == bin_no
        ]
        work[sid] = dict(
            meta=dict(
                channel=name,
                old=old,
                matched=j,
                nearest=sections[nearest]["id"],
                nearest_point=k,
                bin=bin_no,
                ebb=ebb,
                depth=depth,
            ),
            obs=interpolate(obs, times, max_gap=720),
            rows=[],
            i=i,
        )
    for _ in times:
        sv.step([], [])
        p = b.points_from(np.array([sv.points()]), d.net.channels)
        for item in work.values():
            i, m = item["i"], item["meta"]
            row = []
            for j in [m["old"], m["matched"]]:
                section = d.net.channels[i][4][j]
                q, z = -p.q[i][0, j], p.z[i][0, j]
                u, area, rec, _ = b.reconstruct_cudem_section_shipping_velocity(
                    q, z, *section[:2], m["depth"]
                )
                row.extend([q / area, u, abs(rec - q)])
            item["rows"].append(row)
    return work


def main():
    data = {}
    choices = {}
    for period, early in (("earlier", True), ("later", False)):
        data[period] = {}
        for sid, x in sample(early).items():
            y = x["obs"][576:]
            old, oldship, err1, mean, ship, err2 = np.asarray(x["rows"])[576:].T

            def score(v):
                return dict(
                    all=stats(y, v),
                    ebb=stats(y[y > 0], v[y > 0]),
                    flood=stats(y[y < 0], v[y < 0]),
                )

            options = {"old_mean": old, "old_core": oldship, "mean": mean, "core": ship}
            if early:
                # Bound lateral weighting between the section and dredged core.
                valid = np.isfinite(y)
                d = (ship - mean)[valid]
                choices[sid] = float(
                    np.clip(
                        np.dot(d, (y - mean)[valid]) / max(np.dot(d, d), 1e-12), 0, 1
                    )
                )
            options["held_operator"] = mean + choices[sid] * (ship - mean)
            data[period][sid] = dict(
                x["meta"],
                weight=choices[sid],
                max_q_error=max(err1.max(), err2.max()),
                scores={k: score(v) for k, v in options.items()},
            )
            print(
                period,
                sid,
                choices[sid],
                [round(score(v)["all"]["rmse"], 4) for v in options.values()],
                flush=True,
            )
    save("kills", data)


if __name__ == "__main__":
    main()
