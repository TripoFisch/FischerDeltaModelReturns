"""Reject incompatible serialized coastal pairs before publishing a cycle."""
import copy
import json
import os
import shutil
import time
from types import SimpleNamespace

import numpy as np
import pytest

pytest.importorskip("scipy")

from fdmr_runner.handoff import mesh_to_mesh  # noqa: E402


def pair():
    a = {"x": [0., 1., 1., 0.], "y": [0., 0., 1., 1.],
         "triangles": [[0, 1, 2], [0, 2, 3]], "edges": {"coast": [[0, 3]]}}
    b = {"x": [-1., 0., 0., -1.], "y": [0., 0., 1., 1.],
         "triangles": [[0, 1, 2], [0, 2, 3]], "edges": {"bay": [[1, 2]]}}
    return a, b


def test_valid_pair_is_independent_of_numbering_winding_and_edge_order():
    a, b = pair()
    first = mesh_to_mesh("bay", a, "coast", b)
    permutation = np.array([2, 0, 3, 1])
    inverse = np.argsort(permutation)
    other = {"x": np.asarray(b["x"])[permutation].tolist(), "y": np.asarray(b["y"])[permutation].tolist(),
             "triangles": inverse[np.asarray(b["triangles"])[:, ::-1]].tolist(),
             "edges": {"bay": inverse[np.asarray(b["edges"]["bay"])[:, ::-1]].tolist()}}
    second = mesh_to_mesh("bay", a, "coast", other)
    assert first == second
    assert first["shared"] == first["edges"] == 1
    assert first["coverage"]["relocation_m"] == 0.
    assert len(first["seam_sha256"]) == 64


def test_no_declared_join_is_allowed_but_one_sided_or_same_count_stale_join_fails():
    a, b = pair()
    a["edges"] = {}
    with pytest.raises(ValueError, match="one-sided"):
        mesh_to_mesh("bay", a, "coast", b)
    b["edges"] = {}
    assert mesh_to_mesh("bay", a, "coast", b) is None
    a, b = pair()
    b["x"] = [v + .01 for v in b["x"]]
    with pytest.raises(ValueError, match="coordinates differ"):
        mesh_to_mesh("bay", a, "coast", b)


def test_declared_reciprocal_edges_need_actual_connected_opposite_water():
    a, b = pair()
    b["triangles"] = [[0, 2, 3]]  # The declared edge has no adjacent water.
    with pytest.raises(ValueError, match="boundary of both"):
        mesh_to_mesh("bay", a, "coast", b)
    a, b = pair()
    b["x"] = [-v for v in b["x"]]
    with pytest.raises(ValueError, match="donor side"):
        mesh_to_mesh("bay", a, "coast", b)
    a, b = pair()
    a["x"] += [5., 6., 5.]
    a["y"] += [0., 0., 1.]
    a["triangles"] += [[4, 5, 6]]
    with pytest.raises(ValueError, match="disconnected"):
        mesh_to_mesh("bay", a, "coast", b)


def test_variants_validate_their_actual_pair_even_if_base_has_no_join(tmp_path):
    pytest.importorskip("fdmr_py")
    from fdmr_runner import publish

    region = SimpleNamespace(handoffs=[{"from": "bay", "to": "coast"}])
    index = {"reaches": [{"id": "bay", "dims": 2}, {"id": "coast", "dims": 2}]}
    (tmp_path / "geometry").mkdir()
    a, b = pair()
    for key, geometry in (("bay", a), ("coast", b)):
        (tmp_path / "geometry" / f"{key}.json").write_text(json.dumps(geometry), encoding="utf-8")
    publish.version_handoffs(region, tmp_path, index, {"coast"})
    assert index["handoffs"][0]["shared"] == 1
    b["x"] = [v + .01 for v in b["x"]]
    (tmp_path / "geometry/coast.json").write_text(json.dumps(b), encoding="utf-8")
    with pytest.raises(ValueError, match="coordinates differ"):
        publish.version_handoffs(region, tmp_path, index, {"coast"})
    for key, geometry in (("bay", a), ("coast", b)):
        geometry["edges"] = {}
        (tmp_path / "geometry" / f"{key}.json").write_text(json.dumps(geometry), encoding="utf-8")
    with pytest.raises(ValueError, match="no reciprocal seam edges"):
        publish.version_handoffs(region, tmp_path, index, {"coast"})


@pytest.mark.parametrize("both_missing", [False, True])
def test_failed_pair_keeps_previous_current_publication(tmp_path, monkeypatch, both_missing):
    pytest.importorskip("fdmr_py")
    from fdmr_runner import publish
    from test_publish_cycle import REGION, STEP, seeded

    now = int(time.time()) // STEP * STEP - 2 * STEP
    store = seeded(tmp_path / "store.sqlite", now)
    region = tmp_path / "region"
    shutil.copytree(REGION, region)
    with (region / "region.toml").open("a", encoding="utf-8") as handle:
        handle.write('\n[[handoffs]]\nfrom = "bay"\nto = "coast"\n')
    monkeypatch.setattr(publish, "derived", lambda *args, **kwargs: None)
    linked = []
    for rid, geometry in zip(("bay", "coast"), pair()):
        folder = tmp_path / rid
        (folder / "geometry").mkdir(parents=True)
        (folder / "geometry" / f"{rid}.json").write_text(json.dumps(geometry), encoding="utf-8")
        entry = {"id": rid, "kind": "2d-field", "dims": 2, "elements": 4, "layers": 1,
                 "fields": [], "now": publish.utc(now)}
        (folder / "reach.json").write_text(json.dumps(entry), encoding="utf-8")
        linked.append(folder)
    out = tmp_path / "published"
    previous = publish.publish(region, store, out, days=1, datums={}, ahead=1, extra_reaches=linked)
    previous_bytes = (previous / "index.json").read_bytes()
    previous_link = os.readlink(out / "current")
    path = linked[1] / "geometry/coast.json"
    stale = copy.deepcopy(pair()[1])
    stale["edges"] = {}
    # Replace whole: published geometry is deliberately hard-linked to source.
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(stale), encoding="utf-8")
    os.replace(temp, path)
    if both_missing:
        path = linked[0] / "geometry/bay.json"
        stale = copy.deepcopy(pair()[0])
        stale["edges"] = {}
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(stale), encoding="utf-8")
        os.replace(temp, path)
    with pytest.raises(ValueError, match="no reciprocal seam edges" if both_missing else "one-sided"):
        publish.publish(region, store, out, days=1, datums={}, ahead=1, extra_reaches=linked)
    assert os.readlink(out / "current") == previous_link
    assert (previous / "index.json").read_bytes() == previous_bytes
    assert json.loads((previous / "geometry/coast.json").read_text())["edges"] == {"bay": [[1, 2]]}
