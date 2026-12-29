"""Central eighty percent calibration with earlier complete launches only."""

from datetime import date, timedelta
import confirm_trial as study
import confidence as earlier
import gauge_predict as gp
from gauge_predict import pd, np, sites, N, H, json, HERE, digest
from pathlib import Path
from unittest.mock import patch


def read(tag, d, folder, ledger):
    lock = json.loads((HERE / (tag + "-frozen.json")).read_bytes())
    with (
        patch.object(gp, "folder", folder if tag == "confirm" else gp.folder),
        patch.object(gp, "ledger", ledger),
    ):
        data, _, _ = gp.records(d)
    for j, site in enumerate(sites):
        name = d + "-" + site + "-current"
        record = lock[name]
        if "hash" not in record:
            continue
        with np.load(folder / (name + ".npz")) as f:
            p = f["four"]
        assert digest(p) == record["hash"]["four"]
        x = data[j, N - 672 : N]
        mean = max(1.0, float(np.nanmean(x)))
        ratio = max(np.std(x[np.isfinite(x)]), mean * 0.03)
        # Persistence change centered on the earlier daily displacement.
        recent = x[96:] - x[:-96]
        last = np.nanquantile(recent, [0.1, 0.9])
        for day in range(14):
            a = day * 96
            y = data[j, N + a : N + a + 96]
            mask = np.isfinite(y)
            if mask.sum() < 77:
                continue
            obs = y[mask]
            r = obs - p[a : a + 96][mask]
            yield dict(
                error=r,
                last=last,
                unit=1.0,
                level=mean,
                scale=ratio,
                site=site,
                date=d,
                day=day + 1,
            )


def bands():
    previous = []
    for d in earlier.starts:
        previous.extend(read("confidence", d, earlier.folder, gp.ledger))
    rows = []
    for d in study.dates:
        history = [
            s
            for s in previous
            if date.fromisoformat(s["date"]) + timedelta(days=14)
            < date.fromisoformat(d) - timedelta(days=29)
        ]
        assert len({s["date"] for s in history}) == (2 if d.startswith("2018") else 4)
        limits = {}
        for day in range(1, 15):
            records = [s for s in history if s["day"] == day]
            cur = limits[day] = {}
            for subset in ["all", "season"]:
                rec = [
                    s for s in records if subset == "all" or s["date"][5:7] == d[5:7]
                ]
                for norm in ["unit", "level", "scale"]:
                    x = np.concatenate([s["error"] / s[norm] for s in rec])
                    cur[subset + "-" + norm] = (
                        norm,
                        np.quantile(x, [0.1, 0.9]),
                        len(rec),
                        len({s["date"] for s in rec}),
                    )
        for row in read("confirm", d, study.out, study.manifest):
            obs = row["error"]
            options = dict(limits[row["day"]], prior=("unit", row["last"], 1, 0))
            for k, (unit, b, nb, dates) in options.items():
                lo, hi = b * row[unit]
                error = np.maximum(0.0, lo - obs) + np.maximum(0.0, obs - hi)
                rows.append(
                    dict(
                        date=d,
                        site=row["site"],
                        day=row["day"],
                        band=k,
                        n=len(obs),
                        dates=dates,
                        histories=nb,
                        low=lo,
                        high=hi,
                        width=hi - lo,
                        coverage=np.mean(error == 0),
                        score=hi - lo + 10 * error.mean(),
                    )
                )
    t = pd.DataFrame(rows)
    t.to_csv(HERE / "confirm-coverage.csv", index=False, float_format="%.8g")
    t.groupby(["date", "day", "band"], as_index=False).agg(
        stations=("site", "size"),
        count=("n", "sum"),
        coverage=("coverage", "mean"),
        width=("width", "mean"),
        score=("score", "mean"),
    ).to_csv(HERE / "confirm-daily.csv", index=False)


if __name__ == "__main__":
    bands()
