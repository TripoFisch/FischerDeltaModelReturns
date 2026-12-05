"""Reject incomplete evidence and distinguish tag identity from vector order."""
import importlib.util
from pathlib import Path

import pytest


def load(name):
    source = Path(__file__).with_name(name+".py")
    spec = importlib.util.spec_from_file_location("particle_repair_"+name, source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def row():
    score = load("score")
    result = {k: 0 for k in score.LEDGER}
    diag = {"wet_count": 4096, "center_xy": [1, 2], "covariance_xy": [0, 0, 0],
            "y_quantiles": [2]*5, "stored_mass": [10], "stored_water": [100],
            "tagged_xy": [], "snapshot": False, "snapshot_max_tag": 128}
    result.update(t=3600, hours=1, released=4096, accounted=4096, in_water=4096,
                  meshes=[{"inside_mouth": 4096, "in_water": 4096, "handed_on": 0, "x_quantiles": [1]*5,
                           "diagnostics": diag},
                          {"inside_mouth": 0, "in_water": 0, "handed_on": 0, "x_quantiles": [], "diagnostics":
                           {**diag, "wet_count": 0, "center_xy": [], "covariance_xy": [], "y_quantiles": [],
                            "stored_mass": [], "stored_water": []}}],
                  networks=[{"in_water": 0, "handed_on": 0}], golden_gate={k: 0 for k in score.CUMULATIVE})
    result["golden_gate"].update(sample_s=300, now_san_pablo=0, now_suisun_carquinez=0)
    return result


def test_declared_matrix_and_component_bound_are_exact():
    run = load("run")
    assert len(run.cases("isolation")) == 12
    assert len(run.cases("dye")) == 48
    assert len(run.cases("refinement")) == 24
    assert len(run.cases("attribution")) == 4
    assert len(set(run.cases("isolation"))) == 12
    assert sum(len(run.cases(c)) for c in ("isolation", "dye", "refinement"))*2 == 168


def test_complete_clock_and_conservation_are_required():
    score = load("score")
    spec = {"start": 0, "end": 3600, "snapshot_hours": []}
    good = row()
    assert score.checked([good], spec)[0]["stored_fraction"] == 10/4096
    with pytest.raises(ValueError, match="hourly support"):
        score.checked([], spec)
    good["in_water"] -= 1
    with pytest.raises(ValueError, match="accounting"):
        score.checked([good], spec)


def test_nonconservative_join_cannot_hide_in_a_closed_total():
    score = load("score")
    bad = row()
    bad["in_water"] -= 1
    bad["lost_at_join"] = 1
    with pytest.raises(ValueError, match="join mass"):
        score.checked([bad], {"start": 0, "end": 3600, "snapshot_hours": []})


def test_pairs_follow_persistent_tags_and_keep_unmatched_support():
    score = load("score")
    result = score.paired_points([[1, 0, 0], [2, 9, 1], [3, 2, 2]], [[2, 12, 5], [1, 0, 0], [4, 3, 3]])
    assert result == {"paired_tags": 2, "left_only": 1, "right_only": 1,
                      "mean_m": 2.5, "rms_m": pytest.approx(5/2**.5), "max_m": 5}


def test_harness_parity_removes_only_declared_diagnostics():
    score = load("score")
    original = row()
    simple = score.stripped([original])
    assert "diagnostics" in original["meshes"][0]
    assert "diagnostics" not in simple[0]["meshes"][0]
    assert simple[0]["accounted"] == original["accounted"]
    simple[0]["meshes"][0]["inside_mouth"] -= 1
    assert simple != score.stripped([original])


def test_duplicate_snapshot_tags_are_rejected():
    score = load("score")
    bad = row()
    bad["meshes"][0]["diagnostics"]["tagged_xy"] = [[1, 0, 0], [1, 0, 1]]
    with pytest.raises(ValueError, match="duplicate"):
        score.checked([bad], {"start": 0, "end": 3600, "snapshot_hours": []})


def test_same_forcing_paths_with_changed_bytes_are_rejected():
    score = load("score")
    score.same_forcing({"bay/day.fdf": "a", "coast/day.fdf": "b"}, {"coast/day.fdf": "b", "bay/day.fdf": "a"})
    with pytest.raises(ValueError, match="forcing mappings"):
        score.same_forcing({"bay/day.fdf": "a"}, {"bay/day.fdf": "changed"})
    with pytest.raises(ValueError, match="forcing mappings"):
        score.same_forcing({"bay/day.fdf": "a", "coast/day.fdf": "b"}, {"bay/day.fdf": "a"})


def test_per_reach_inventory_and_unit_count_must_match_mass():
    score = load("score")
    bad = row()
    bad["networks"][0]["in_water"] = 1
    with pytest.raises(ValueError, match="Per-reach inventory"):
        score.checked([bad], {"start": 0, "end": 3600, "snapshot_hours": []})
    bad = row()
    bad["meshes"][0]["diagnostics"]["wet_count"] -= 1
    with pytest.raises(ValueError, match="unit wet parcel"):
        score.checked([bad], {"start": 0, "end": 3600, "snapshot_hours": []})


def test_copied_field_aliases_require_mesh_day_bijection_and_exact_bytes():
    score = load("score")
    spec = {"meshes": [{"id": "bay", "days": ["/original/bay/01.fdf"]},
                       {"id": "coast", "days": ["/original/coast/01.fdf"]}]}
    declared = [{"mesh": "bay", "path": "/copied/bay/01.fdf", "sha256": "a"},
                {"mesh": "coast", "path": "/copied/coast/01.fdf", "sha256": "b"}]
    current = {"/original/bay/01.fdf": "a", "/original/coast/01.fdf": "b"}
    copied = {d["path"]: d["sha256"] for d in declared}
    proof = score.mesh_forcing_bijection(spec, declared, current, copied.__getitem__)
    assert len(proof) == 2 and all(row["paths_differ"] for row in proof)
    with pytest.raises(ValueError, match="Duplicate mesh/day"):
        score.mesh_forcing_bijection(spec, declared+declared[:1], current, copied.__getitem__)
    with pytest.raises(ValueError, match="Missing or extra"):
        score.mesh_forcing_bijection(spec, declared[:1], current, copied.__getitem__)
    with pytest.raises(ValueError, match="bytes differ"):
        score.mesh_forcing_bijection(spec, declared, {**current, "/original/bay/01.fdf": "changed"}, copied.__getitem__)
    with pytest.raises(ValueError, match="bytes differ"):
        score.mesh_forcing_bijection(spec, declared, current, lambda path: "changed")
