"""Read verification only after checking all delivery file hashes."""

from blind_map import SCR, HERE, sha, json, np, save
from region_review import csv_rows, CASES


def evaluate():
    frozen = {}
    for c in CASES:
        file = SCR / "extra" / (c + "-frozen.npz")
        info = json.loads((HERE / (c + "-blind-map.json")).read_bytes())
        assert sha(file) == info["series"]
        frozen[c] = file, info["points"]
    from western_score import observations, FOLDER

    verify = json.loads((FOLDER / "verification.json").read_bytes())
    refs = {}
    rows = []
    for c, (file, points) in frozen.items():
        logs = {}
        with np.load(file) as x:
            t = x["t"]
            lead = (t - t[0] + 900) / 3600
            for site in ("SNC", "CYG"):
                records, logs[site] = observations(c, site, t, verify)
                for freq, a in records.items():
                    for key in ("ec", "raw"):
                        y = a[key]
                        hold = a["hold"]
                        for j, (label, ch, pos) in enumerate(points):
                            if not label.startswith(site + "-"):
                                continue
                            for band, lo, hi in [
                                ("whole", 0, 336),
                                ("week1", 0, 168),
                                ("week2", 168, 336),
                                ("day14", 312, 336),
                            ]:
                                ok = np.isfinite(y) & (lead > lo) & (lead <= hi)
                                if ok.sum() < 24:
                                    continue
                                row = dict(
                                    case=c,
                                    site=site,
                                    channel=ch,
                                    where=label.split("-")[1],
                                    position=pos,
                                    duration=freq,
                                    source=key,
                                    band=band,
                                    n=int(ok.sum()),
                                )
                                for name in ["cloudzero", "inverse", "hold"]:
                                    if name == "hold" and not np.isfinite(hold):
                                        row[name] = row[name + "_bias"] = None
                                        continue
                                    q = x[name][:, j] if name != "hold" else hold
                                    d = (q - y)[ok]
                                    row[name] = float(np.mean(d * d) ** 0.5)
                                    row[name + "_bias"] = float(d.mean())
                                row["change_pct"] = 100 * (
                                    row["inverse"] / row["cloudzero"] - 1
                                )
                                rows.append(row)
        refs[c] = logs
    save("blind-windows.json", dict(archive=verify["hashes"], support=refs))
    csv_rows("blind-windows", rows)
    for f in "EH":
        for band in ("whole", "week1", "week2", "day14"):
            u = [
                r
                for r in rows
                if r["where"] == "agency"
                and r["source"] == "ec"
                and r["duration"] == f
                and r["band"] == band
            ]
            if u:
                print(
                    f,
                    band,
                    len(u),
                    np.mean([w["cloudzero"] for w in u]),
                    np.mean([w["inverse"] for w in u]),
                    sum(w["change_pct"] < 0 for w in u),
                    max(w["change_pct"] for w in u),
                )


if __name__ == "__main__":
    evaluate()
