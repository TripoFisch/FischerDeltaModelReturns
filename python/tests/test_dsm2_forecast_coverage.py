"""Real Delta publication: only additive metadata changes, including short padded EC."""

import hashlib
import json
from types import SimpleNamespace

import numpy as np
import pytest

h5py = pytest.importorskip("h5py")
pytest.importorskip("fdmr_py")

from fdmr_runner import delta, network_timescales  # noqa: E402
from fdmr_plugins.dsm2 import grid  # noqa: E402


@pytest.mark.parametrize("have_ec", [True, False])
def test_actual_publication_preserves_native_geometry_and_fdf_bytes(tmp_path, monkeypatch, have_ec):
    t0, day = 1764201600, 86400
    hydro, ec = tmp_path / "hydro.h5", tmp_path / "ec.h5"
    with h5py.File(hydro, "w") as h:
        count = day // 300 + 1
        ds = h.create_dataset("hydro/data/channel flow", data=np.ones((count, 1, 2)))
        ds.attrs["start_time"], ds.attrs["interval"] = [b"2025-11-26 16:00:00"], [b"5min"]
        h.create_dataset("hydro/data/channel avg area", data=np.ones((count, 1)))
        h.create_dataset("hydro/data/channel stage", data=np.ones((count, 1, 2)))
        h.create_dataset("hydro/geometry/channel_bottom", data=np.zeros((2, 1)))
    with h5py.File(ec, "w") as h:
        h.create_dataset("output/constituent_names", data=np.array([b"ec"]))
        ds = h.create_dataset("output/channel avg concentration", data=np.full((49, 1, 1), 100.))
        ds.attrs["start_time"], ds.attrs["interval"] = [b"2025-11-26 16:00:00"], [b"15min"]
        h.create_dataset("output/reservoir concentration", data=np.zeros((49, 1, 0)))
    inputs = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (hydro, ec)}
    monkeypatch.setattr(delta.output, "files", lambda _: {"tidefile": hydro, "ec": ec if have_ec else None,
                                                       "temperature": tmp_path / "none", "sediment": tmp_path / "none"})
    monkeypatch.setattr(grid, "load", lambda *a: ([{}], []))
    monkeypatch.setattr(grid, "read_channels", lambda *a: [])
    monkeypatch.setattr(grid, "read_extras", lambda *a: None)
    monkeypatch.setattr(grid, "read_params", lambda *a: [])
    monkeypatch.setattr(grid, "read_widths", lambda *a: [])
    monkeypatch.setattr(grid, "geometry", lambda *a, **k: {"nodes": [], "elements": [{}]})
    monkeypatch.setattr(grid, "add_extras", lambda geo, *a, **k: geo)
    monkeypatch.setattr(delta, "with_banks", lambda params, *a: params)
    monkeypatch.setattr(delta, "vertical_checks", lambda *a: None)
    from fdmr_runner import region
    monkeypatch.setattr(region, "load_region", lambda *a: SimpleNamespace(reaches=[]))
    monkeypatch.setattr(delta.writer, "certainty_for", lambda *a: (3600, .3))
    monkeypatch.setattr(delta.writer, "swap_link", lambda *a: None)
    monkeypatch.setattr(delta.writer, "prune_folders", lambda *a: None)
    monkeypatch.setattr(network_timescales, "carry", lambda *a: None)
    cfg = {"grid": "unused", "reach": "net"}
    old = delta.publish_run(tmp_path, cfg, tmp_path, t0, t0 + day, tmp_path / "old")
    new = delta.publish_run(tmp_path, cfg, tmp_path, t0, t0 + day, tmp_path / "new", requested_duration_s=day)
    for path in old.rglob("*"):
        if path.is_file() and path.name != "reach.json":
            assert path.read_bytes() == (new / path.relative_to(old)).read_bytes()
    assert inputs == {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (hydro, ec)}
    original, changed = (json.loads((p / "reach.json").read_text()) for p in (old, new))
    coverage = changed.pop("forecast_coverage")
    assert len(changed.pop("problems")) == 1
    assert changed == original
    flow, quality = coverage["fields"]["flow"], coverage["fields"]["ec"]
    assert flow["native"]["missing_targets"] == 0 and flow["published"]["missing_targets"] == 1
    assert quality["native"]["missing_targets"] == (48 if have_ec else 96)
    assert quality["published"]["missing_targets"] == (1 if have_ec else 96)
    assert quality["native_and_published"]["missing_targets"] == (48 if have_ec else 96)
    assert coverage["source_validity"] == "unknown" and coverage["finite_values"] == "not_assessed"
    if not have_ec:
        from fdmr_runner.dsm2_coverage import publication
        from fdmr_runner.forecast_coverage import Window
        direct = publication(Window(t0, day), hydro, None, new, "net", changed["time"]["days"])
        assert direct["fields"]["ec"]["native_axis"] is None
        assert direct["record_extent_status"] == "partial" and direct["native_files"]["ec"] is None
