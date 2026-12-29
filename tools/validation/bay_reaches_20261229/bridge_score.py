"""Compare point forecasts with and without access to the original eight sites."""

from meter_bridge import (
    BANDS,
    BANK,
    CASES,
    LIMIT,
    SCR,
    STRESS,
    TRACK,
    assembly,
    csv_rows,
    np,
    save,
)
from region_review import compare, qual, observed
from new_stations import supplement


def score(flag, names):
    cols = {
        ("gauge" + flag + "_" + mode + "_" + arm): (mode, arm)
        for mode in ("all", "guard")
        for arm in names
    }
    label = "point-" + flag
    rows = observed(list(cols))
    csv_rows(label + "-errors", rows)
    detail, ratings = qual(list(cols))
    extra = []
    for c in CASES:
        h, y, original, sites, z = assembly(c, list(cols))
        with np.load(SCR / (c + "-" + flag + "-shifted.npz")) as f:
            available = f["hold"]
        if flag == "plain":
            np.testing.assert_equal(available, original)
        for j, site in enumerate(sites):
            for band, (lo, hi) in dict(BANDS, week1=(0, 168)).items():
                keep = (h > lo) & (h <= hi) & np.isfinite(y[:, j])
                if keep.sum() < 24:
                    continue

                def err(v):
                    return np.mean((v - y[keep, j]) ** 2) ** 0.5

                r = dict(
                    case=c,
                    band=band,
                    site=site,
                    n=int(keep.sum()),
                    excluded=2 <= j < 10,
                    hold=err(original[j]) if np.isfinite(original[j]) else None,
                    contemporaneous=err(available[j])
                    if np.isfinite(available[j])
                    else None,
                )
                for a, x in z.items():
                    r[a] = err(x[keep, j])
                extra.append(r)
    save(label + "-pairs.json", ratings)
    csv_rows(label + "-holds", extra)
    supplement(label, list(cols))
    summary = []
    for col, (mode, arm) in cols.items():
        for band in [*BANDS, "week1", "all"]:
            panel = [
                s
                for s in extra
                if s["band"] == band or band == "all" and s["band"] in BANDS
            ]
            stats = compare(panel, col)
            q = [v for v in panel if v["contemporaneous"] != None]
            primary = stats["hold"]["all"]
            special = stats["hold"]["excluded"]
            summary.append(
                dict(
                    mode=mode,
                    arm=arm,
                    period=band,
                    samples=len(panel),
                    rmse=stats["after"],
                    prior=stats["before"],
                    mean_pct=stats["mean_pct"],
                    median_pct=stats["median_pct"],
                    better=stats["better"],
                    over5=stats["above5"],
                    worst_pct=stats["worst_pct"],
                    worst=" / ".join(stats["worst"]),
                    held_wins=primary["after"],
                    held_n=primary["n"],
                    extra_wins=special["after"],
                    extra_n=special["n"],
                    timely_n=len(q),
                    timely_wins=sum(s[col] < s["contemporaneous"] for s in q),
                )
            )
            if (
                band == "whole"
                and (flag == "plain" or arm == "relax")
                and mode == "guard"
            ):
                print(
                    flag,
                    arm,
                    round(stats["after"], 2),
                    round(stats["mean_pct"], 2),
                    stats["above5"],
                    primary["after"],
                    ratings["whole5"][col]["wins"],
                )
    csv_rows(label + "-summary", summary)


if __name__ == "__main__":
    for flag in STRESS:
        score(flag, TRACK + (BANK if flag == "plain" else LIMIT))
