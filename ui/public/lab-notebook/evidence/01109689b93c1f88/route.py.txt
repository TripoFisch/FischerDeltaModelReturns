"""Reachable water up to each sill, without allowing diagonal shortcut paths."""

import heapq
import json
import os
from pathlib import Path

import numpy as np
import prism_mesh as mesh
import shoal_modes as old
from scipy.ndimage import binary_dilation, label

HERE = Path.cwd()
WORK = Path(os.environ["ST"])
BANK = Path(os.environ["BANK"])
PREVIOUS = Path(os.environ["SHOAL"])
assert HERE.name == "bay_intertidal_20261229" and WORK.name == "intertidal"
assert BANK.name == "shoal" and PREVIOUS.name == "bay_shoal_20261229"
assert WORK == mesh.STORE
PIX = mesh.PIXEL
YEAR = ("2022", "2020")
PAIR = {"parts": "compound", "fine": "compound300"}
LEVELS = (0.0, 0.5, 1.0, 1.5, 2.0)
save = mesh.dump
sha = mesh.checksum


def read(path):
    return json.loads(Path(path).read_bytes())


def frozen(name):
    src = Path(name + ".sha256")
    for row in src.read_text().splitlines():
        h, f = row.split("  ", 1)
        assert Path(f).name == f and sha(Path(f)) == h
    return sha(src)


def source():
    info = read(old.PRISM / "survey.json")
    path = old.ATLAS / "bed.npz"
    assert info["sha256"]["pixel_data"] == sha(path)
    assert sha(mesh.REGION / "display_water.json") == info["sha256"]["mapped"]
    return dict(np.load(path, allow_pickle=False))


def assign(ids, z, allowed):
    """Fix each parcel when reached by the lowest active flood front.

    Equal front costs prefer the fewest steps, then the lowest source ID.
    Never transmit a low path's owner through another mobile cell.
    """
    active = ids >= 0
    assert np.isfinite(z[active]).all() and np.isfinite(z[allowed]).all()
    rows, cols = ids.shape
    allowed = allowed & ~active
    t = np.where(active, z, np.inf)
    distance = np.where(active, 0, -1)
    owner = ids.copy()
    queue = []

    def visit(row, col):
        s = t[row, col]
        o = owner[row, col]
        steps = distance[row, col] + 1
        for i, j in ((row - 1, col), (row, col - 1), (row, col + 1), (row + 1, col)):
            if 0 <= i < rows and 0 <= j < cols and allowed[i, j] and owner[i, j] < 0:
                heapq.heappush(queue, (max(s, z[i, j]), steps, o, i, j))

    for r, c in zip(*np.nonzero(active & binary_dilation(allowed)), strict=True):
        visit(int(r), int(c))
    while queue:
        high, d, key, r, c = heapq.heappop(queue)
        if owner[r, c] < 0:
            t[r, c] = high
            distance[r, c] = d
            owner[r, c] = key
            visit(r, c)
    attached = (owner >= 0) & ~active
    assert not np.any(attached & ~allowed)
    assert np.array_equal(np.isfinite(t), owner >= 0)
    assert np.all(t[attached] >= z[attached]) and np.all(distance[attached] > 0)
    return owner, t, distance


def check(ids, z, allowed, sill, levels):
    # Independent binary connected-component labels at selected thresholds.
    area = {}
    active = ids >= 0
    for h in levels:
        wet = (active | allowed) & (z <= h)
        components, total = label(wet)
        source = np.unique(components[active & wet])
        assert 0 not in source
        reached = np.isin(components, source) & ~active
        assert np.array_equal(reached, (sill <= h) & ~active)
        area[str(h)] = {
            "pixels": int(reached.sum()),
            "pools": int(total - len(source)),
            "reached_m2": int(reached.sum() * PIX**2),
            "unreached_m2": int((wet & ~active & ~reached).sum() * PIX**2),
        }
    return area


def synthetic():
    z = np.array([[-1.0, 0.9, -0.5, 9.0], [-1.0, 0.3, 0.2, 9.0], [9.0, 9.0, 9.0, -1.0]])
    ids = np.full(z.shape, -1)
    ids[0, 0] = 0
    cells = z < 8.0
    owner, sill, steps = assign(ids, z, cells)
    assert sill[0, 2] == 0.3 and steps[0, 2] == 4 and owner[0, 2] == 0
    assert np.isinf(sill[2, 3])
    check(ids, z, cells, sill, (0.0, 0.299, 0.3, 0.9))
    twins = np.array([[1, -1, 0]])
    roots, h, _ = assign(twins, np.array([[-1.0, 0.5, -1.0]]), twins < 0)
    assert roots[0, 1] == 0 and h[0, 1] == 0.5
    return {
        "alternative_m": float(sill[0, 2]),
        "steps": int(steps[0, 2]),
        "isolated": True,
        "tie_owner": int(roots[0, 1]),
    }


def verify_patch(tag, data, mask):
    grid, sites, _ = old.survey(tag)
    ids, journal = mesh.patches(mask, mesh.SPACING[tag] // PIX, False)
    np.testing.assert_array_equal(ids, grid["ids"])
    count = np.bincount(ids[mask])
    total = np.bincount(ids[mask], weights=data["depth"][mask])
    np.testing.assert_array_equal(count * PIX**2, grid["cells"])
    np.testing.assert_allclose(total * PIX**2, grid["volume"], rtol=1.0e-11)
    network = mesh.segments(
        data["depth"], ids, data["gate"], data["east"], mesh.SPACING[tag] // PIX
    )
    for k, v in network.items():
        np.testing.assert_array_equal(v, grid[k])
    assert all(sites[k]["accepted"] for k in mesh.VALID)
    return {
        "support": journal,
        "area_m2": int(count.sum() * PIX**2),
        "volume_m3": float(total.sum() * PIX**2),
        "interfaces": len(network["a"]),
    }, ids


def run():
    lock = frozen("paths")
    assert not Path("paths.json").exists()
    info = synthetic()
    data = source()
    d = data["depth"]
    finite = np.isfinite(d)
    mobile = finite & (d > 0.1)
    mask, coast = mesh.connected(mobile)
    # No unmeasured, omitted ocean or open river pixels become new mouths.
    candidates = data["wet"] & finite & ~mask
    audit = {
        "identity": lock,
        "test": info,
        "source": coast,
        "unmapped_core_m2": int((mask & ~data["wet"]).sum() * PIX**2),
        "mapped_without_bed_m2": int((~finite & data["wet"]).sum() * PIX**2),
        "eligible_finite_m2": int(candidates.sum() * PIX**2),
        "cases": {},
    }
    reference = None
    for tag in PAIR:
        report, ids = verify_patch(tag, data, mask)
        owner, sill, distance = assign(ids, -d, candidates)
        attached = (owner >= 0) & ~mask
        counts = check(ids, -d, candidates, sill, LEVELS)
        if reference is None:
            reference = sill
        else:
            np.testing.assert_array_equal(sill, reference)
        report.update(
            levels=counts,
            attached_m2=int(attached.sum() * PIX**2),
            unattached_m2=int((candidates & ~attached).sum() * PIX**2),
            raised_m2=int((attached & (sill > -d + 1.0e-9)).sum() * PIX**2),
            max_steps=int(distance.max()),
            longest_m=int(distance.max() * PIX),
        )
        path = WORK / (tag + "-routes.npz")
        assert not path.exists()
        np.savez_compressed(path, owner=owner, sill=sill, steps=distance)
        report.update(file=path.name, sha256=sha(path))
        audit["cases"][tag] = report
        print(tag, counts, flush=True)
    save("paths", audit)


def load(tag):
    metadata = read("paths.json")
    assert metadata["identity"] == frozen("paths")
    info = metadata["cases"][tag]
    file = WORK / info["file"]
    assert file.name == tag + "-routes.npz" and sha(file) == info["sha256"]
    return dict(np.load(file, allow_pickle=False))


if __name__ == "__main__":
    run()
