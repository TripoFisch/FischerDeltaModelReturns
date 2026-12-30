"""Resample the original surface using the recorded acquisition grid and mask."""

import json
import sys

import numpy as np
from pyproj import Transformer
import rasterio

from study import (
    BEGIN,
    MIDDLE,
    END,
    HERE,
    root,
    states,
    choices,
    metadata,
    receipts,
    inside,
    z,
    mark,
    representation,
    tile,
    test,
    pool,
    digest,
)
from imagery import read_pixels, IDS, BLOCK, KX, KY

MODES = ("common", "centre", "footprint")


class Sampling:
    def __init__(self, day):
        source = next(
            x["item"] for x in metadata["scenes"] if x["acquisition"][:10] == day
        )
        with (
            rasterio.open(root / (source + ".tif")) as sensor,
            rasterio.open(root / "terrain.tif") as survey,
        ):
            lon, lat, quality = read_pixels(sensor)
            self.shape = quality.shape
            # Each image sample is assigned to exactly one source ground cell
            # using the identical centre convention as the earlier QA test.
            ii = np.floor((lon - BLOCK.lon0) * KX / BLOCK.dx).astype(int)
            jj = np.floor((lat - BLOCK.lat0) * KY / BLOCK.dx).astype(int)
            self.cover = (ii >= 0) & (jj >= 0) & (ii < BLOCK.nx) & (jj < BLOCK.ny)
            self.block_id = (ii + BLOCK.nx * jj)[self.cover]
            sr, sc = rasterio.transform.rowcol(
                survey.transform, lon.ravel(), lat.ravel()
            )
            extent = (sr >= 0) & (sc >= 0) & (sr < z.shape[0]) & (sc < z.shape[1])
            self.centre = (sr.clip(0, z.shape[0] - 1), sc.clip(0, z.shape[1] - 1))
            centre_ok = extent & inside[self.centre]
            # Project every survey sample. Each sample contributes only to
            # the Landsat pixel containing its centre in the image CRS.
            project = Transformer.from_crs(survey.crs, sensor.crs, always_xy=True)
            r0, c0 = sensor.index(
                *project.transform(float(lon[0, 0]), float(lat[0, 0]))
            )
            assert sensor.index(
                *project.transform(float(lon[-1, -1]), float(lat[-1, -1]))
            ) == (r0 + lon.shape[0] - 1, c0 + lon.shape[1] - 1)
            rows, cols = np.indices(z.shape)
            x, y = survey.transform * (cols.ravel() + 0.5, rows.ravel() + 0.5)
            rr, cc = rasterio.transform.rowcol(
                sensor.transform, *project.transform(x, y)
            )
            rr -= r0
            cc -= c0
            frame = (rr >= 0) & (cc >= 0) & (rr < lon.shape[0]) & (cc < lon.shape[1])
            assert not np.any(inside.ravel() & ~frame)
            ix = rr * lon.shape[1] + cc
            total = np.bincount(ix[frame], minlength=lon.size)
            self.ix = ix[inside.ravel()]
            self.count_ground = np.bincount(self.ix, minlength=lon.size)
            self.ok = (
                centre_ok & (self.count_ground > 0) & (2 * self.count_ground >= total)
            ).reshape(lon.shape)
        self.clear = (quality & 0b111011) == 0
        self.full = self.count(np.ones_like(self.clear))
        self.good = self.count(self.clear)
        observed = self.count(self.clear & ((quality & 128) != 0))
        enough = self.good * 2 >= self.full
        rebuilt = np.stack(
            [
                np.where(enough, decision.astype(int), -1)
                for decision in [
                    2 * observed > self.good,
                    10 * observed >= 9 * self.good,
                ]
            ]
        )
        np.testing.assert_array_equal(rebuilt, states[day])
        self.supported = enough & (self.count(self.clear & ~self.ok) == 0)
        self.all_pixels = self.supported & (self.count(~self.ok) == 0)
        self.data = dict(
            image=source,
            clear_pixels=int(self.good.sum()),
            all_pixels=int(self.full.sum()),
            eligible=int(enough.sum()),
            common=int(self.supported.sum()),
            fallback=int((enough & ~self.supported).sum()),
            common_all=int(self.all_pixels.sum()),
            clear_gaps=int((self.all_pixels & (self.good < self.full)).sum()),
        )

    def count(self, flag):
        return np.bincount(self.block_id, flag[self.cover], minlength=len(BLOCK.bed))[
            IDS
        ].astype(int)

    def candidate(self, h, base):
        vote = np.bincount(self.ix, (z[inside] < h).astype(int), minlength=self.ok.size)
        masks = {
            "centre": z[self.centre] < h,
            "footprint": 2 * vote > self.count_ground,
        }
        out = {"common": base}
        for key, value in masks.items():
            pixels = value.reshape(self.shape)
            valid = 2 * self.count(pixels & self.clear) > self.good
            all_samples = 2 * self.count(pixels) > self.full
            out[key] = np.where(self.supported, valid, base)
            out[key + "_all"] = np.where(self.all_pixels, all_samples, base)
        return out


def run(day, grid, field, control, thresh, curve):
    folds = []
    for original in control["folds"]:
        phase = original["train"]
        hold = tile != phase
        observed = states[day][field]
        volume = original["start_m3"] if day == BEGIN else original["requested_m3"][day]
        head = curve.elevation(volume)
        baseline = thresh < head
        np.testing.assert_array_equal(baseline, mark(z[inside] < head))
        trial = grid.candidate(head, baseline)
        scores = {}
        for category, domain in [
            ("all", hold),
            ("supported", hold & grid.supported),
            ("cloud_pair", hold & grid.all_pixels),
        ]:
            scores[category] = {
                k: test(v, observed, domain, baseline)
                for k, v in trial.items()
                if category == "cloud_pair" or k in MODES
            }
        if day != BEGIN:
            assert scores["all"]["common"] == original["control"][day]
        folds.append(
            dict(train=phase, head_m=float(head), fixed_m3=volume, scores=scores)
        )
    results = {}
    for category, keys in folds[0]["scores"].items():
        results[category] = {
            key: pool([fold["scores"][category][key] for fold in folds]) for key in keys
        }
    assert results["all"]["common"]["cells"] == grid.data["eligible"]
    assert results["supported"]["common"]["cells"] == grid.data["common"]
    return dict(folds=folds, combined=results)


def main():
    baseline = json.loads((HERE / "results.json").read_bytes())
    assert baseline["inputs"] == receipts()
    threshold, curve = representation(True)
    summary = {k: [] for k in MODES[1:]}
    days = {}
    for day in [BEGIN, MIDDLE, END]:
        grid = Sampling(day)
        reports = {}
        for field, name in enumerate(choices):
            case = run(
                day, grid, field, baseline["suites"][name + "_faces"], threshold, curve
            )
            reports[name] = case
            for method in summary:
                if day == MIDDLE and field == 0:
                    for part in case["folds"]:
                        scored = part["scores"]["all"]
                        if scored[method]["error"] >= scored["common"]["error"]:
                            summary[method].append(
                                [day, name, "no gain", part["train"]]
                            )
                else:
                    scored = case["combined"]["all"]
                    if scored[method]["error"] > scored["common"]["error"]:
                        summary[method].append([day, name, "pooled loss"])
        days[day] = dict(support=grid.data, tests=reports)
        print(day, grid.data)
        for name, c in reports.items():
            print(
                name,
                {
                    group: {k: v["error"] for k, v in checks.items()}
                    for group, checks in c["combined"].items()
                },
            )
    report = dict(
        control=digest(HERE / "results.json"),
        script=digest(HERE / "pixels.py"),
        dates=days,
        gates={k: dict(promising=not v, failures=v) for k, v in summary.items()},
    )
    blob = (json.dumps(report, indent=2, allow_nan=False) + "\n").encode()
    destination = HERE / "pixels.json"
    if destination.is_file():
        assert destination.read_bytes() == blob
    else:
        with destination.open("xb") as out:
            out.write(blob)
    print(report["gates"], digest(destination))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Supply the private event cache with assertions enabled")
    main()
