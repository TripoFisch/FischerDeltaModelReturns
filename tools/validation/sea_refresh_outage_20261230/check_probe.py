"""Fresh single-response controls, separate from the retained outage histories."""

import shutil
from pathlib import Path

import pytest
from renewal_cases import REGION, T0, H, Service, h5py
from renewal_policy import first_rejected, frozen_sea, unsupported


def test_only_recorded_gaps_can_change_request_order():
    todo = [("currents", 3, 4), ("level", 3, 4), ("temperature", 3, 4)]
    assert first_rejected(todo, [{"kind": "level", "fetched": 0}]) is None
    rejected = [{"kind": "temperature", "missing_on_mesh": 4}]
    assert first_rejected(todo, rejected) == 2
    assert first_rejected(todo[:2], rejected) is None


@pytest.mark.parametrize(
    "kind,name,where",
    [
        ("currents", "uo", "surface"),
        ("currents", "vo", "column"),
        ("salinity", "so", "column"),
        ("temperature", "thetao", "surface"),
        ("level", "zos", "point"),
    ],
)
def test_independent_response_support(tmp_path: Path, kind, name, where):
    sea = frozen_sea()
    cfg = dict(sea.load(REGION), box=[3.0, 51.6, 3.3, 51.8], days_back=0)
    toolbox = Service("ordinary", cfg)
    sea.prepare_grid(cfg, tmp_path, "fixture", run=toolbox)
    assert (
        sea.fetch(cfg, tmp_path, "fixture", [(kind, T0, T0 + H)], None, toolbox, T0)
        == 1
    )
    (entry,) = sea.ledger(tmp_path)
    original = tmp_path / "files" / entry["file"]
    assert unsupported(sea, cfg, tmp_path, original, kind) is None
    separate = tmp_path / "changed-copy.nc"
    shutil.copyfile(original, separate)
    with h5py.File(separate, "r+") as file:
        if where == "surface":
            file[name][1, 0, 4, 5] = -999.0
        elif where == "column":
            file[name][1, :, 4, 5] = -999.0
        else:
            file[name][1, 4, 5] = -999.0
    assert unsupported(sea, cfg, tmp_path, separate, kind) == T0 + H
    assert unsupported(sea, cfg, tmp_path, original, kind) is None


def test_no_imputation_across_depths(tmp_path):
    sea = frozen_sea()
    cfg = dict(sea.load(REGION), box=[3.0, 51.6, 3.3, 51.8], days_back=0)
    toolbox = Service("ordinary", cfg)
    sea.prepare_grid(cfg, tmp_path, "fixture", run=toolbox)
    assert (
        sea.fetch(
            cfg, tmp_path, "fixture", [("currents", T0, T0 + H)], None, toolbox, T0
        )
        == 1
    )
    (entry,) = sea.ledger(tmp_path)
    separate = tmp_path / "changed-copy.nc"
    shutil.copyfile(tmp_path / "files" / entry["file"], separate)
    with h5py.File(separate, "r+") as file:
        file["depth"][2] = 2.0
    with pytest.raises(ValueError, match="depths"):
        unsupported(sea, cfg, tmp_path, separate, "currents")
