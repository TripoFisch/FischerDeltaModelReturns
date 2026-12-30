"""Keep the issued water fixed and change only the predicted footprint."""

from functools import lru_cache
import numpy as np
import rasterio
from rasterio.windows import from_bounds
from scipy.ndimage import convolve

from compare import (
    load,
    IDS,
    HERE,
    WEST,
    NORTH,
    imagery,
    z,
    inside,
    index,
    report,
    back,
    sha,
)
from district import grid
from fields import HERE as OLD, PAIRS, geometry, inputs, loss_rates, read
from forward import fit
from frame import tile, denominator

BOX = (631305, 4228485, 638775, 4235775)
XS = np.arange(BOX[0] + 15, BOX[2], 30)
YS = np.arange(BOX[3] - 15, BOX[1], -30)
U, V = np.meshgrid(XS, YS)
CELLS = grid(*back.transform(U, V))
SAMPLE = np.isin(CELLS, IDS)
IX = np.searchsorted(IDS, CELLS[SAMPLE])
N = len(IDS)
DEN = np.bincount(IX, minlength=N)
assert np.all(DEN > 0)
ALL = ("control", "centre", "median", "area", "cross", "wide")


def count(y):
    return np.bincount(IX, weights=y[SAMPLE], minlength=N)


def fractions(day, info, labels):
    # Flags enter verification only. Sample every pixel in a prediction.
    row = info["photos"][day]
    path = imagery.root / (row["item"] + ".tif")
    assert sha(path) == row["sha256"]
    with rasterio.open(path) as src:
        assert src.crs.to_epsg() == 32610
        w = from_bounds(*BOX, src.transform)
        assert all(abs(i - round(i)) < 1e-7 for i in w.todict().values())
        qa = src.read(1, window=w)
        assert qa.shape == SAMPLE.shape
    ok = (qa & 59) == 0
    n = count(ok)
    f = np.where(2 * n >= DEN, count(ok & ((qa & 128) != 0)) / np.maximum(n, 1), -1.0)
    for i, b in enumerate((f > 0.5, f >= 0.9)):
        assert np.array_equal(np.where(f >= 0, b, -1), labels[i])
    return f


def filters(field):
    assert np.isfinite(field).all()
    for key in ("cross", "wide"):
        kernel = (
            np.full((3, 3), 1 / 16)
            if key == "wide"
            else np.array([[0, 0.125, 0], [0.125, 0, 0.125], [0, 0.125, 0]])
        )
        kernel[1, 1] = 0.5
        out = convolve(field, kernel, mode="reflect")
        assert kernel.sum() == 1 and abs(float(out.sum() - field.sum())) < 1e-6
        yield key, out


def check():
    for val in (1.0, 0.0, 0.5):
        a = np.full((18, 13), val)
        for k, b in filters(a):
            assert np.array_equal(b, a)
    example = np.zeros((12, 12))
    example[6, 6] = 1
    assert [int(np.count_nonzero(b)) for k, b in filters(example)] == [5, 9]
    boundary = np.where(SAMPLE)
    assert min(boundary[0].min(), boundary[1].min()) > 0
    assert (
        boundary[0].max() + 1 < SAMPLE.shape[0]
        and boundary[1].max() + 1 < SAMPLE.shape[1]
    )


class Observe:
    def __init__(self):
        self.grid, pieces = load()
        assert pieces == read(HERE / "survey.json")["pieces"]
        self.ids = np.searchsorted(IDS, index[inside])
        assert np.all(np.bincount(self.ids, minlength=N) <= denominator)
        # The original denominator includes permanent-water pixels, but the
        # volume and storage calculation excludes them. Mirror that exclusion.
        from terrain import water

        for y in range(0, len(self.grid), 80):
            a = self.grid[y : y + 80]
            r, c = np.indices(a.shape)
            lon, lat = back.transform(WEST + c + 0.5, NORTH - r - 0.5 - y)
            row = np.floor((38.27 - lat) / 0.0001).astype(int)
            col = np.floor((lon + 121.51) / 0.0001).astype(int)
            ok = np.isin(grid(lon, lat), IDS)
            assert np.all(
                (row[ok] >= 0) & (row[ok] < 800) & (col[ok] >= 0) & (col[ok] < 1000)
            )
            a[~ok | water[row.clip(0, 799), col.clip(0, 999)]] = 32767
        y0 = NORTH - BOX[3]
        x0 = BOX[0] - WEST
        self.views = self.grid[y0 : y0 + 30 * len(YS), x0 : x0 + 30 * len(XS)].reshape(
            len(YS), 30, len(XS), 30
        )
        self.centres = self.views[:, 14:16, :, 14:16].mean(axis=(1, 3)) * 0.01

    @lru_cache(None)
    def fields(self, h, empty):
        base = np.bincount(self.ids, weights=z[inside] < h, minlength=N) / denominator
        if empty:
            assert not np.any(base)
            return {k: base for k in ALL}
        # A > half area vote means at least 451 of 900 native samples.
        area = (self.views < h * 100.0).mean(axis=(1, 3))
        maps = dict(
            centre=self.centres < h, median=area > 0.5, area=area, **dict(filters(area))
        )
        assert all(np.min(a) >= 0 and np.max(a) <= 1.00000001 for a in maps.values())
        return dict(control=base, **{k: count(a) / DEN for k, a in maps.items()})


def metrics(f, obs, truth, core, prior):
    wet = f >= 0.9 if core else f > 0.5
    false = int(np.sum(wet & ~truth))
    miss = int(np.sum(~wet & truth))
    return dict(
        false_wet=false,
        false_dry=miss,
        error=false + miss,
        observed=int(truth.sum()),
        iou=float((wet & truth).sum() / (wet | truth).sum())
        if (wet | truth).any()
        else None,
        fixed=int(np.sum((prior != truth) & (wet == truth))),
        harmed=int(np.sum((prior == truth) & (wet != truth))),
        absolute_fraction_sum=float(np.abs(f - obs).sum()),
        n=len(f),
    )


def compare():
    check()
    info, labels, clock = inputs()
    assert info == read(OLD / "fields.json")
    model, beds, curve = geometry()
    original = read(OLD / "scores.json")
    observed = {
        day: fractions(day, info, labels[day])
        for day in ("1986-04-06", "1986-04-22", "1986-05-08")
    }
    reader = Observe()
    rows = []
    for core, name in enumerate(("majority", "core")):
        for prior, issue in PAIRS:
            target = original[name][issue]["next_full"]
            elapsed = (clock[issue] - clock[prior]).total_seconds()
            lead = (clock[target] - clock[issue]).total_seconds()
            assert elapsed > 0 and lead > 0
            for phase in (0, 1):
                ref = original[name][issue]["folds"][phase]
                b = beds[core]
                y0, y1 = labels[prior][core], labels[issue][core]
                h0, h1, n = fit(b, y0, y1, phase)
                assert (h0, h1, n) == fit(
                    b,
                    np.where(tile == phase, y0, -1),
                    np.where(tile == phase, y1, -1),
                    phase,
                )
                for mode, q in [
                    ("jones", loss_rates()["jones"][1]),
                    ("volume", model.estimate("volume", h0, h1, elapsed)),
                ]:
                    h, empty = model.advance("volume", h1, q, lead)
                    residual = abs(
                        curve.volume(h)
                        - max(0.0, curve.volume(h1) - max(q, 0.0) * lead)
                    )
                    assert residual < 1e-4
                    views = reader.fields(h, empty)
                    use = (tile != phase) & (observed[target] >= 0)
                    truth = labels[target][core][use].astype(bool)
                    stats = {
                        k: metrics(
                            a[use], observed[target][use], truth, core, b[use] < h
                        )
                        for k, a in views.items()
                    }
                    old = ref["methods"][mode]["scores"][target]
                    assert all(
                        stats["control"][k] == old[k]
                        for k in ("error", "false_wet", "false_dry")
                    )
                    assert stats["control"]["fixed"] == stats["control"]["harmed"] == 0
                    rows.append(
                        dict(
                            definition=name,
                            rate=mode,
                            test=target,
                            earlier=prior,
                            issue=issue,
                            training_half=phase,
                            n=n,
                            initial_level_m=h1,
                            loss_m3s=q,
                            head_m=h,
                            residual_m3=float(residual),
                            empty=bool(empty),
                            scores=stats,
                        )
                    )
    assert len(rows) == 24
    return rows


def pool(rows):
    sums = {}
    for name in ("majority", "core"):
        for mode in ("jones", "volume"):
            group = [r for r in rows if r["rate"] == mode and r["definition"] == name]
            assert len(group) == 6
            for k in ALL:
                data = [r["scores"][k] for r in group]

                def total(q):
                    return [sum(x[q] for x in data[i : i + 2]) for i in (0, 2, 4)]

                harm = [
                    r["scores"][k]["error"] - r["scores"]["control"]["error"]
                    for r in group
                ]
                sums["_".join([name, mode, k])] = dict(
                    n=total("n"),
                    error=total("error"),
                    change=harm,
                    per_day_fraction_mae=[
                        e / n
                        for e, n in zip(total("absolute_fraction_sum"), total("n"))
                    ],
                    passes=max(harm) <= 0 and sum(harm[:2]) < 0 and sum(harm[2:4]) < 0,
                )
    return sums


if __name__ == "__main__":
    assert __debug__
    rows = compare()
    data = pool(rows)
    for key, r in data.items():
        print(key, r["error"], r["passes"], r["change"][:4])
    report(
        dict(
            sources={f: sha(OLD / f) for f in ("scores.json", "fields.json")},
            rows=rows,
            max_storage_discrepancy_m3=max(r["residual_m3"] for r in rows),
            totals=data,
        ),
        HERE / "shoreline.json",
    )
