"""Compact auditable statistics per issue, preserving the common masks.

Release no raw water levels, velocities, terrain or third-party predictions.
"""

from pathlib import Path

import numpy as np

from prism_levels import INTERIOR, STORE, YEARS, archive, curves, generate
from prism_mesh import checksum, dump
from prism_meter import BANDS, vectors


def levels(year):
    t, observed, _, dates = archive(year)
    rows = curves(year, t)
    models, _ = generate(year, t, observed, dates, rows, 1)
    keys = list(models)
    values = np.stack(list(models.values()), axis=-1)[:, :, 2:]
    target = observed[np.searchsorted(t, dates)[:, None] + np.arange(1, 337)][:, :, 2:]
    errors = values - target[..., None]
    out = {"dates": dates, "models": np.array(keys), "sites": np.array(INTERIOR)}
    for name, (a, b) in BANDS.items():
        v = errors[:, a - 1 : b]
        ok = np.isfinite(v).all(3)
        ok &= (ok.sum(1) >= 0.9 * (b - a + 1))[:, None]
        x = np.where(ok[..., None], v, 0.0)
        out[name + "_n"] = ok.sum(1)
        out[name + "_sum"] = x.sum(1)
        out[name + "_absolute"] = abs(x).sum(1)
        out[name + "_squared"] = (x * x).sum(1)
    return out


def currents(path):
    src = dict(np.load(path))
    obs = src.pop("observed")
    dates = src.pop("dates")
    src.pop("vertical")
    src.pop("published")
    axis = vectors(path.stem.split("-")[-1].split("_")[0])
    out = {"dates": dates, "models": np.array(list(src))}
    y = np.stack(list(src.values()), axis=-2)
    error = y - obs[:, :, None, :]
    for name, (a, b) in BANDS.items():
        ell = slice(a - 1, b)
        v = error[:, ell]
        ok = np.isfinite(v).all((2, 3))
        ok &= (ok.sum(1) >= 0.70 * (b - a + 1))[:, None]
        x = np.where(ok[..., None, None], v, 0.0)
        flood = obs[:, ell] @ axis
        active = ok & (abs(flood) > 0.1)
        wrong = ((y[:, ell] @ axis) * flood[..., None] <= 0) & active[..., None]
        out[name + "_n"] = ok.sum(1)
        out[name + "_active"] = active.sum(1)
        out[name + "_wrong"] = wrong.sum(1)
        out[name + "_sum"] = (x @ axis).sum(1)
        out[name + "_absolute"] = np.linalg.norm(x, axis=3).sum(1)
        out[name + "_squared"] = (x * x).sum((1, 3))
    return out


def main():
    meta = {}
    for year in YEARS:
        meta[f"levels-{year}"] = levels(year)
    for path in sorted(STORE.glob("observed-*.npz")):
        meta[path.stem.replace("observed", "vector")] = currents(path)
    assert len(meta) == 17
    result = {f"{key}_{k}": arr for key, row in meta.items() for k, arr in row.items()}
    path = Path("issue-sums.npz")
    np.savez_compressed(path, **result)
    dump(
        "issue-sums",
        {
            "file": path.name,
            "sha256": checksum(path),
            "bands": BANDS,
            "reports": {r: checksum(Path(r + ".json")) for r in meta},
        },
    )


if __name__ == "__main__":
    main()
