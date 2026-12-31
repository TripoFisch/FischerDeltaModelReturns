"""Regression coverage for native FDF access. No real gauge or forecast data required."""
from datetime import datetime, timezone
from io import BytesIO
import json
import struct

import numpy as np
import pytest

from fdmr_runner.native import Cycle, stage
from fdmr_runner.native.fields import layout, MISSING, TRANSPORT
from fdmr_runner.native.mesh import Mesh

DATE = "2026-12-31"
T0 = int(datetime(2026, 12, 31, tzinfo=timezone.utc).timestamp())
DAY = f"{DATE}.fdf"


def fdf(*, reach="test", start=T0, version=1, dims=2, layers=1, cols=None):
    def string(text):
        return struct.pack("<H", len(text)) + text.encode()
    if cols is None:
        cols = [("u", "m/s", 1, [1, 2, 3, MISSING, 1, 2, 3, 4]),
                ("level", "m", 0, [0.0] * 8)]
    raw = struct.pack("<4sHH", b"FDF1", version, 0) + string(reach)
    raw += struct.pack("<BIIIqIH", dims, 4, layers, 2, start, 3600, len(cols))
    pixels = b""
    for name, unit, kind, values in cols:
        raw += string(name) + string(unit) + struct.pack("<Bdd", kind, 0.25, 0.0)
        pixels += np.asarray(values, dtype="<i2" if kind else "<f4").tobytes()
    return raw + pixels


def geometry():
    return dict(reach="test", dims=2, x=[0, 1, 1, 0], y=[0, 0, 1, 1], lon=[0, 1, 1, 0],
                lat=[0, 0, 1, 1], triangles=[[0, 1, 2], [0, 2, 3]],
                edges={"open": [[0, 1]]}, depth_m=[2, 3, -1, 5])


def issue(root):
    entry = dict(id="test", dims=2, elements=4, fields=["u", "level"])
    index = dict(format="fdmr-flow-field", format_version=[1, 3], reaches=[entry],
                 region="fixture", cycle="20261231T0000Z", version="ours",
                 time=dict(start=DATE + "T00:00Z", step_s=3600, days=[DATE]))
    (root / "test").mkdir(parents=True)
    (root / "geometry").mkdir()
    (root / "index.json").write_text(json.dumps(index))
    (root / "geometry/test.json").write_text(json.dumps(geometry()))
    (root / "test" / DAY).write_bytes(fdf())
    return root


def test_field_timing_mask_and_identity(tmp_path):
    source = issue(tmp_path / "original")
    reach = Cycle(source).reaches["test"]
    water = reach.read(T0).water()
    assert water.wet.tolist() == [True, True, False, True]
    assert water.edge_depth_m[0, 0] == 2.5
    assert np.isnan(water.edge_depth_m[0, 1])
    assert not water.fully_wet.any()
    assert reach.mesh.neighbours.tolist() == [[-1, -1, 1], [0, -1, -1]]
    assert reach.mesh.interior_nodes([0]).tolist() == [1]
    with pytest.raises(KeyError):
        reach.read(T0 + 1)
    assert reach.run_day(DATE) == fdf()
    step = reach.read(T0)
    assert not step.fields["level"].flags.writeable and not step.fields["u"].flags.writeable
    np.testing.assert_equal(step.fields["u"][0], [.25, .5, .75, np.nan])


def test_transaction_and_quantization(tmp_path):
    source = issue(tmp_path / "original")
    identity = tmp_path / "copy"
    receipt = stage(source, identity)
    assert not receipt["versions"][0]["changed"]
    assert not (source / "test" / DAY).samefile(identity / "test" / DAY)
    target = tmp_path / "edited"

    def trial(step):
        if step.time == T0:
            yield step.replacement("u", [0, 1], [-.375, .875])

    result = stage(source, target, rules={("ours", "test", "flow", DATE): trial}, link_unchanged=True)
    assert len(result["versions"][0]["changed"]) == 1
    assert (source / "geometry/test.json").samefile(target / "geometry/test.json")
    assert not (source / "test" / DAY).samefile(target / "test" / DAY)
    assert (source / "test" / DAY).read_bytes() == fdf()
    c = Cycle(target)
    np.testing.assert_equal(c.read("test", T0).fields["u"][0], [-.5, 1, .75, np.nan])
    np.testing.assert_equal(c.read("test", T0 + 3600).fields["u"][0], [.25, .5, .75, 1])
    with pytest.raises(ValueError):
        stage(target, tmp_path / "nested")
    with pytest.raises(ValueError):
        stage(source, source / "nested")
    with pytest.raises(ValueError):
        stage(source, target)


@pytest.mark.parametrize("slot,value,field", [(2, .3, "u"), (3, .3, "u"), (-1, .3, "u"),
                                             (4, .3, "u"), (1, .5, "level"), (1, np.nan, "u"),
                                             (0, 11000, "u")])
def test_dry_missing_invalid_or_protected(tmp_path, slot, value, field):
    source = issue(tmp_path / "original")
    def invalid(step):
        yield step.replacement(field, [slot], [value])

    with pytest.raises(ValueError):
        stage(source, tmp_path / "bad", rules={("ours", "test", "flow", DATE): invalid})
    assert not (tmp_path / "bad").exists()
    assert (source / "test" / DAY).read_bytes() == fdf()


def test_stale_and_ambiguous_edits(tmp_path):
    source = issue(tmp_path / "original")
    reach = Cycle(source).reaches["test"]
    def twice(step):
        yield step.replacement("u", [1], [0.0])
        yield step.replacement("u", [1], [1.0])

    with pytest.raises(ValueError, match="overlapping"):
        reach.run_day(DATE, rule=twice)
    stale = reach.read(T0 + 3600).replacement("u", [0], [1])
    with pytest.raises(ValueError, match="belongs"):
        reach.run_day(DATE, rule=lambda _: [stale])
    with pytest.raises(ValueError, match="unavailable"):
        stage(source, tmp_path / "bad", rules={("other", "test", "flow", DATE): twice})


def test_bad_inventory_and_time(tmp_path):
    source = issue(tmp_path / "original")
    path = source / "test" / DAY
    for data in (fdf(start=T0+3600), fdf(reach="elsewhere"), fdf()[:-1], fdf() + b"!"):
        path.write_bytes(data)
        with pytest.raises(ValueError):
            Cycle(source)
    path.write_bytes(fdf())
    extra = source / "other.fdf"
    extra.write_bytes(fdf())
    with pytest.raises(ValueError, match="not associated"):
        stage(source, tmp_path / "extra")
    extra.unlink()
    desc = json.loads((source / "index.json").read_bytes())
    desc["versions"] = {"list": [{"id": "ours"}, {"id": "alternate"}]}
    (source / "index.json").write_text(json.dumps(desc))
    with pytest.raises(ValueError, match="inventory"):
        stage(source, tmp_path / "missing")


def test_edges_and_invalid_geometry():
    g = geometry()
    src = Mesh.from_geometry(g)
    peer = Mesh.from_geometry(dict(g, edges={"peer": [[1, 0]]}))
    assert src.matching_edges("open", peer, "peer") == [((0, 0), (0, 0))]
    for invalid in [dict(g, edges={"cut": [[2, 0]]}), dict(g, depth_m=[1]),
                    dict(g, triangles=[[0, 1, 3], [0, 1, 2]]),
                    dict(g, triangles=[[0, 0, 1]]), dict(g, triangles=[[0, 2, 1]])]:
        with pytest.raises(ValueError):
            Mesh.from_geometry(invalid)


def test_transport_uses_same_rules_as_rust():
    plain = [("u", "m/s", 0, [0]*8), ("v", "m/s", 0, [0]*8), ("level", "m", 0, [0]*8)]
    transport = [(name, "m3/s", 0, [0]*8) for name in sorted(TRANSPORT)]
    complete = plain + transport
    assert layout(BytesIO(fdf(cols=complete, version=2))).version == 2
    with pytest.raises(ValueError):
        layout(BytesIO(fdf(cols=complete)))
    for bad in [plain, complete[:-1], complete[1:], complete + [("transport_x", "m3/s", 0, [0]*8)]]:
        with pytest.raises(ValueError):
            layout(BytesIO(fdf(cols=bad, version=2)))


@pytest.mark.parametrize("enabled", [False, True])
def test_finish_preserves_issued_values(tmp_path, enabled):
    from fdmr_runner.publish import _finish_cycle

    source = issue(tmp_path / ".building-fixture")
    final = tmp_path / "ready"
    _finish_cycle(source, final, native_fields=enabled)
    assert not source.exists()
    assert (final / "test" / DAY).read_bytes() == fdf()
    assert ("native_fields" in json.loads((final / "index.json").read_text())) == enabled
    assert not (tmp_path / "current").exists()


def test_failed_native_validation_cannot_issue(tmp_path):
    from fdmr_runner.publish import _finish_cycle

    source = issue(tmp_path / ".building-fixture")
    (source / "unknown.fdf").write_bytes(b"unmatched")
    with pytest.raises(ValueError, match="not associated"):
        _finish_cycle(source, tmp_path / "ready", native_fields=True)
    assert not (tmp_path / "ready").exists()
    assert (source / "test" / DAY).read_bytes() == fdf()
