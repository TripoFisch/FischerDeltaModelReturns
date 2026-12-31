"""Verify the frozen watershed carrier, reader interoperability and isolated local edits."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import fdmr_py
import numpy as np

from fdmr_runner.native import Cycle, stage


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(root):
    return {p.relative_to(root): digest(p) for p in sorted(root.rglob("*")) if p.is_file()}


def sample_support(cycle):
    """Compare every decoded sample and mask to the canonical Rust FDF reader."""
    samples = missing = 0
    for reach in cycle.reaches.values():
        for day in reach.days.values():
            f = day.layout
            raw = day.path.read_bytes()
            *header, fields = fdmr_py.read_field_file(str(day.path))
            assert header == [f.reach, f.dims, f.elements, f.layers, f.steps, f.start, f.stride]
            assert [(n, u) for n, u, _ in fields] == [(c.name, c.unit) for c in f.columns]
            for name, _, values in fields:
                col = f.column(name)
                data = col.decode(f.raw(raw, col)).ravel()
                oracle = np.asarray(values, dtype=np.float32)
                assert np.array_equal(data, oracle, equal_nan=True), (reach.id, day.path.name, name)
                samples += len(data)
                missing += int(np.isnan(data).sum())
    return samples, missing


def unsupported(reach, epoch, group):
    try:
        reach.read(epoch, group)
    except KeyError:
        return True
    return False


def experiment(root: Path, scratch: Path):
    baseline = inventory(root)
    output = scratch / "identity"
    receipt = stage(root, output, link_unchanged=True)
    assert mapped_paths(output) == set(baseline)
    assert all(not v["changed"] for v in receipt["versions"])
    versions = {}
    for sub in (Path("."), Path("versions/ours")):
        cycle = Cycle(output / sub)
        index = cycle.index
        version = index["version"]
        assert index["region"] == "sf-bay-delta" and index["now"] == "2026-12-31T01:15Z"
        contract = index.pop("native_fields")
        assert index == json.loads((root / sub / "index.json").read_bytes())
        assert contract["mode"] == "prescribed"
        assert len(cycle.reaches) == 19 and len(cycle.routes) == 18
        ocean = [r for r in cycle.routes if r["kind"] == "mesh-edges"]
        assert len(ocean) == 1 and len(ocean[0]["paired_sides"]) == 66
        samples, missing = sample_support(cycle)
        bay = cycle.reaches["bay"]
        wind_end = contract["reaches"]["bay"]["families"]["wind"]["last_utc_s"]
        assert unsupported(bay, wind_end + 3600, "wind")
        assert bay.read(wind_end + 3600, "flow")
        versions[version] = dict(
            values=samples, missing=missing,
            last_wind_utc=datetime.fromtimestamp(wind_end, timezone.utc).isoformat(),
            delta_elements=cycle.reaches["delta"].entry["elements"],
            shared_sides=len(ocean[0]["paired_sides"]),
            reach_fields={rid: {g: data["samples"] for g, data in r["families"].items()}
                          for rid, r in contract["reaches"].items()},
        )
    for rel, h in baseline.items():
        if rel in (Path("index.json"), Path("versions/ours/index.json")):
            assert not (root / rel).samefile(output / rel)
        else:
            assert (root / rel).samefile(output / rel) and digest(output / rel) == h

    # A two-slot exchange on one bed-layer frame tests isolation. It is not
    # a salt transport law and says nothing about calibration or skill.
    date = "2026-12-31"
    frame = bay.read(1798678800, "layers")
    original = frame.fields["salinity"][2]
    water = frame.water()
    mesh = bay.mesh
    assert np.array_equal(np.isfinite(frame.sigma_depths()[-1]), water.wet)
    candidates = np.flatnonzero(water.fully_wet)
    allowed = mesh.interior_nodes(candidates)
    band = frame.reach.days["layers", date].layout.column("salinity")
    adjacent = mesh.triangles[candidates, :2]
    adjacent = adjacent[np.isin(adjacent, allowed).all(axis=1)]
    distinct = np.abs(original[adjacent[:, 0]] - original[adjacent[:, 1]]) > 0.2
    slots = adjacent[distinct][0]
    assert np.isfinite(original[slots]).all()

    def exchange(step):
        if step.time == frame.time:
            yield step.replacement("salinity", slots, original[slots[::-1]], layer=2)

    overlay = scratch / "overlay"
    rules = {("ours", "bay", "layers", date): exchange}
    trial = stage(root, overlay, rules=rules, link_unchanged=True)
    changed = [e["path"] for v in trial["versions"] for e in v["changed"]]
    assert changed == ["bay/2026-12-31.layers.fdf"]
    rel = Path("versions/ours") / changed[0]
    expected = inventory(overlay)
    assert set(expected) == set(baseline)
    diffs = [p for p, h in expected.items() if p.suffix == ".fdf" and baseline[p] != h]
    assert diffs == [rel]
    assert not (overlay / rel).samefile(root / rel)
    assert inventory(root) == baseline
    control = (root / rel).read_bytes()
    altered = (overlay / rel).read_bytes()
    file = bay.days["layers", date].layout
    assert len(altered) == len(control)
    ref = bytearray(control)
    ix = file.times.index(frame.time)
    # Build a second expected result by permuting raw codes directly.
    codes = file.raw(ref, band)
    codes[ix, 2, slots] = codes[ix, 2, slots[::-1]]
    assert altered == bytes(ref)
    rust = {k: v for k, _, v in fdmr_py.read_field_file(str(overlay / rel))[-1]}
    result = np.asarray(rust["salinity"]).reshape(file.steps, file.layers, file.elements)[ix, 2]
    assert np.array_equal(result[slots], original[slots[::-1]])
    assert np.array_equal(np.isnan(result), np.isnan(original))
    assert Cycle(overlay / "versions/ours").index["native_fields"]["mode"] == "experimental-overlay"
    return dict(identity=receipt, support=versions, overlay=dict(version="ours",
                affected_paths=1, path=str(rel), field="salinity", layer=2, t=frame.time,
                slots=slots.tolist(), before=digest(root / rel), after=digest(overlay / rel)),
                source_unchanged=True)


def mapped_paths(root):
    return {p.relative_to(root) for p in root.rglob("*") if p.is_file()}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without Python optimization so all checks execute")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(dir=args.source.resolve().parent) as tmp:
        result = experiment(args.source, Path(tmp))
    print("Verified", {k: (v["values"], v["missing"]) for k, v in result["support"].items()})
    args.receipt.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf8")
