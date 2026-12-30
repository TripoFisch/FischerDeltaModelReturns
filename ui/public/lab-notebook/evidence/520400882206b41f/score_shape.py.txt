"""Open only the previous thirteen checks after verifying all forecast digests."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

from freeze_shape import digest, read, controls, DATES, PRIOR, CACHE, OLD, HERE, BASE
from shape_model import OPTIONS

METHODS = BASE + OPTIONS
REFERENCE = "60e0fedd49c519a6a50946102496e23c51f0c4491cb3bbe3c97c9f466b9f615a"


def bands(cut, n):
    r = {"five": (0, 480)}
    if cut == "actual":
        r.update(week2=(672, n), d14=(1248, n), whole=(0, n))
    else:
        r["week"] = (0, n)
    r.update({f"day{i//96+1:02d}": (i, min(n, i + 96)) for i in range(0, n, 96)})
    return r


def summarize(rows, methods=METHODS):
    out = dict(records=len(rows), readings=sum(r[2] for r in rows))
    if not rows:
        return out
    x = np.stack([r[3] for r in rows])
    errors = x[:, :, 0]
    for j, m in enumerate(methods):
        diff = errors[:, j] - errors[:, methods.index("mean")]
        out[m] = dict(rmse=float(errors[:, j].mean()), mae=float(x[:, j, 1].mean()),
                      wins=int((diff < -1.e-5).sum()), losses=int((diff > 1.e-5).sum()),
                      large=int((diff > .05 * errors[:, METHODS.index("mean")] + 1.e-5).sum()),
                      beats_hold=int((errors[:, j] < errors[:, 0] - 1.e-5).sum()))
    return out


def score(directory, save, methods=METHODS, receipts_path=HERE / "receipts.json"):
    inputs, earlier, original = controls()
    receipts = json.loads(receipts_path.read_bytes())
    locked = {key: read(directory / (key + ".npz"), d["locked"]) for key, d in receipts.items()}
    assert len(locked) == 26 and digest(PRIOR / "joined.csv") == REFERENCE
    with (PRIOR / "joined.csv").open() as stream:
        baseline = {(r["case"], r["cut"], r["station"], r["band"]): r for r in csv.DictReader(stream)}
    buckets = {}
    long = []
    verified = 0
    for case in DATES:
        a = inputs["cases"][case]
        for cut in ("actual", "week"):
            key = case + "-" + cut
            if cut == "actual":
                target = read(OLD / "proof" / (case + "-match.npz"), a["target"])
            else:
                target = read(CACHE / "cards" / (case + "-week.npz"), earlier[case]["verification"])
            n = len(target["t"])
            f = locked[key]
            assert n == (a["n"] if cut == "actual" else 672)
            np.testing.assert_array_equal(f["t"][:n], target["t"])
            assert f["t"][0] == receipts[key]["launch"] + 900
            group = a["group"]
            for band, (start, end) in bands(cut, n).items():
                for criterion in ("original", "dense"):
                    buckets.setdefault((group, cut, band, criterion), [])
                actual = target["y"][start:end]
                predictions = np.stack([f[m][start:end] for m in methods], axis=-1)
                for j, site in enumerate(inputs["stations"]):
                    y = actual[:, j]
                    ok = np.isfinite(y)
                    has = site in original[key]["meter"]
                    listed = baseline.get((case, cut, site, band))
                    if not band.startswith("day"):
                        assert listed and int(listed["slots"]) == len(ok) and int(listed["n"]) == ok.sum()
                        assert int(listed["eligible"]) == int(has)
                        verified += 1
                    if not has or ok.sum() < 24:
                        if listed:
                            assert listed["mean"] == ""
                        continue
                    errors = predictions[ok, j] - y[ok, None]
                    assert np.isfinite(errors).all()
                    scores = np.stack([np.mean(errors**2, axis=0)**.5, np.mean(abs(errors), axis=0)], axis=1)
                    if listed:
                        for i, name in enumerate(BASE):
                            assert abs(float(listed[name]) - scores[i, 0]) < 1.e-6
                    row = (site, case, int(ok.sum()), scores)
                    buckets[group, cut, band, "original"].append(row)
                    if ok.sum() >= .8 * len(ok):
                        buckets[group, cut, band, "dense"].append(row)
                    if band in ("whole", "week", "five", "week2", "d14"):
                        long.append([case, group, cut, band, site, int(ok.sum()), len(ok),
                                     *[round(float(x), 6) for x in scores.flat]])
    assert verified == len(baseline) == 13 * 43 * 6
    with (save / "stations.csv").open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["case","group","cut","band","station","n","slots",
                         *[m+"_"+k for m in methods for k in ("rmse","mae")]])
        writer.writerows(long)
    result = {}
    for (group, cut, band, rule), items in buckets.items():
        result["_".join([group, cut, band, rule])] = summarize(items, methods)
    (save / "groups.json").write_text(json.dumps(result, allow_nan=False, indent=1)+"\n")
    print("Verified rows", verified, "eligible station periods", len(long))
    print("Group count and mean RMSE in uS/cm", *methods)
    for name,row in result.items():
        if row["records"] and any("_"+k+"_" in name for k in ("whole","week","five","d14","week2")):
            print(name, row["records"], *[round(row[m]["rmse"],3) for m in methods])


if __name__ == "__main__":
    score(Path(sys.argv[1]), Path(sys.argv[2]))
