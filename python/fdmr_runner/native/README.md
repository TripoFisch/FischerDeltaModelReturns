# Native watershed fields

This adapter reads one issued version at a time. It preserves the existing FDF files and adds a native_fields object to each index. Both indexes keep their original issuance time, sources, calibration, components, time axes and model version. The numerical baseline retains external fields wherever the issue uses them. A successful identity test says nothing about forecast skill.

## Read a single sample

Use an immutable local cycle. An alternate version lives under versions/ours in the Bay–Delta case. The units, fields and sample coverage of each reach remain independent.

```python
from pathlib import Path
from fdmr_runner.native import Cycle

cycle = Cycle(Path("issued/versions/ours"))
bay = cycle.reaches["bay"]
instant = bay.days["layers", "2026-12-31"].layout.times[1]
sample = bay.read(instant, "layers")
salinity_at_bed = sample.fields["salinity"][-1]
water = sample.water()
interfaces = sample.sigma_depths()
```

Time is integer UTC seconds. Fields use [layer, slot] order. A missing field sample remains NaN. A missing instant raises KeyError. Each reach retains its full geometry and metadata. A slot in a network is a channel, junction followed by pool, or pool link depending on its group. Mesh fields live on nodes. Mesh cells are counter-clockwise triangles. A node shared by multiple triangles can only be isolated from unselected neighbours when the complete incident fan is selected. Use mesh.interior_nodes to restrict edits. A positive water column at a node does not prove every adjacent triangle is wet.

A paired mesh side identifies an exact common segment in the projected plane. Parcel handoffs preserve the published routes. They do not automatically route a hydraulic or tracer correction into another model.

## Identity and local trials

Run `python -m fdmr_runner.native SOURCE NEW_FOLDER` using Python 3.11 or later with NumPy. The target must be absent and outside SOURCE. Use `--link-unchanged` only on the same filesystem with immutable inputs and outputs. Modifying files in place after hard linking would corrupt the original. The adapter writes changes into fresh files. A failed transaction leaves no published pointer.

```python
from fdmr_runner.native import stage

def local(step):
    if step.time == instant:
        yield step.replacement("salinity", slots, predicted_psu, layer=2)

rules = {("ours", "bay", "layers", "2026-12-31"): local}
report = stage(Path("issued"), Path("private-trial"), rules=rules)
```

The caller supplies selected slots and predictions with identical shapes. Predictions must fit the original field encoding. A rule sees prescribed values at exactly one sample and may keep its own state. The caller must separately establish time alignment, wet support, balance and held-out validation. An overlay preserves the original diagnostics and is research-only. It cannot be used to reissue or regrade forecasts.

## Native index

Schema 1 identifies each version, geometry digest, source, extension start, vertical datum where available, and connections. A family lists its units, layer and slot counts, sampling interval, sample count and disjoint time windows. Every window includes the first second and excludes the stop. Mode prescribed preserves the original fields. Mode experimental-overlay also records hashes of the files that changed.

The experiment and reproduction scripts are in tools/validation/watershed_native_fields_20261231. The regression fixtures are in python/tests/test_native_fields.py.

### Scheduled publication

Use `python -m fdmr_runner.publish` with `--native-fields` on a complete
watershed issue. The publisher runs each version through its own cells
after assembling the reaches and before moving the current pointer.
It preserves the upstream fields and all recorded numerical predictions.
Missing or inconsistent files stop the conversion before a public switch.
No experimental replacements are available through this option. Keep
candidate runs separate so they never receive the control's score.
