"""Compare changes across fields with equal-spacing observations shifted inside both fields."""

import numpy as np
from field_sources import HERE, sha, emit
from rice_budget import samples, lookup, anchor
from pixels import cases
from channel_grid import make
from support import group


def shifts(ids, area, n=5):
    if area.dtype != bool or ids.shape != area.shape:
        raise ValueError("Matching grids required")
    h, w = area.shape
    ri, ci = np.indices(area.shape)
    for horizontal, vertical in [(1, 0), (0, 1), (1, 1), (-1, 1)]:
        # The pair at step 0 should cross a field limit. Steps +/- n
        # give two controls inside the corresponding fields.
        delta = horizontal + w * vertical
        diagonal = vertical != 0 and horizontal != 0
        stop = int(np.floor(n / (2**0.5))) if diagonal else n
        legal = (
            (ri >= stop + 1)
            & (ci >= stop + 1)
            & (ri < h - stop - 1)
            & (ci < w - stop - 1)
            & area
        )
        p = np.flatnonzero(legal.ravel())
        field = ids.ravel()
        left, right = field[p], field[p + delta]
        keep = (left >= 0) & (right >= 0) & (left != right)
        for step in range(-stop, stop + 2):
            idx = p + step * delta
            keep &= area.ravel()[idx] & (field[idx] == (left if step <= 0 else right))
        yield (
            diagonal,
            p[keep, None]
            + delta * np.array([0, 1, -stop, 1 - stop, stop, 1 + stop])[None, :],
        )


def discordance(visible, wet, indices):
    keep = visible.ravel()[indices].all(axis=1)
    w = wet.ravel()[indices[keep]]
    return [int(keep.sum()), *((w[:, ::2] != w[:, 1::2]).sum(axis=0).tolist())]


def checks():
    ids = np.zeros((30, 60), int)
    ids[:, 30:] = 1

    def test(ids):
        active = ids >= 0
        idx = np.concatenate([i for diag, i in shifts(ids, active) if not diag], axis=0)
        n = len(idx)
        assert n > 0 and discordance(active, ids == 1, idx) == [n, n, 0, 0]
        return n

    assert test(ids) == test(ids.T) == test(ids[:, ::-1])
    return dict(transpose=True, reverse=True)


def summary(rows):
    result = {}
    for period in ("first", "later", "ordinary", "moderate", "broad", "all"):
        data = [r for r in rows.values() if period in ("all", r["flow"], r["era"])]
        report = result[period] = {}
        for test in list(rows.values())[0]["scores"]:
            observations = [
                r["scores"][test] for r in data if r["scores"][test][0] >= 50
            ]
            if not observations:
                report[test] = None
                continue
            a = np.array(observations, float)
            diffs = (a[:, 1] - a[:, 2:].mean(axis=1)) / a[:, 0]
            pooled = a[:, 1:].sum(axis=0) / a[:, 0].sum()
            report[test] = dict(
                dates=len(a),
                pairs=int(a[:, 0].sum()),
                pooled=pooled.tolist(),
                mean_change=float(diffs.mean()),
                no_best=float(np.delete(diffs, diffs.argmax()).mean())
                if len(a) > 1
                else None,
                better=int((diffs > 0).sum()),
            )
    return result


def run():
    groups = make().masks
    area = groups["reach"] & ~groups["corridor"]
    items = {}
    for subset, where in [("whole", area), ("away", area & ~anchor())]:
        shifts0 = list(shifts(lookup(2020)[0], where))
        for flag in (True, False):
            items[subset + ("_diagonal" if flag else "_face")] = np.concatenate(
                [ids for diag, ids in shifts0 if diag == flag]
            )
    rows = {}
    for era in ("first", "later"):
        for day, r in cases(era).items():
            rows[day] = dict(
                flow="ordinary" if r["discharge"] < 50 else group(r["discharge"]),
                era=era,
                scores={
                    zone + "_" + sensor: discordance(*pair, i)
                    for zone, i in items.items()
                    for sensor, pair in samples(r).items()
                },
            )
    return dict(
        source=sha(HERE / "land.json"),
        tests=checks(),
        available={k: len(v) for k, v in items.items()},
        days=rows,
        totals=summary(rows),
    )


if __name__ == "__main__":
    r = run()
    print(r["available"])
    for period, item in r["totals"].items():
        for k in (
            "whole_face_green_nir",
            "away_face_green_nir",
            "away_face_green_swir",
            "away_diagonal_green_nir",
        ):
            v = item[k]
            print(
                period,
                k,
                None
                if v is None
                else [
                    v["dates"],
                    v["pairs"],
                    round(v["mean_change"], 4),
                    None if v["no_best"] is None else round(v["no_best"], 4),
                ],
            )
    emit(r, "contrast")
