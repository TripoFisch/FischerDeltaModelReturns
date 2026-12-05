"""Compact public inputs retain declared support without inventing neighbors."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SPEC = importlib.util.spec_from_file_location("contest_compact", HERE/"compact_cubic_audit.py")
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)


def fixture_inputs(folder):
    geo = {"x": [0., 2., 0.], "y": [0., 0., 3.], "triangles": [[0, 1, 2]],
           "depth_m": [2., 3., 4.], "edges": {"bay": [[0, 1]], "open": [[1, 2]]}}
    for name in ["coast.json", "bay.json"]:
        (folder/name).write_text(json.dumps(geo))
    fields = {key: np.zeros((2, 3 if key in C.COAST else 2)) for key in C.COAST+C.BAY}
    path = folder/"fields-000.npz"
    np.savez(path, hour_indices=[0, 2], t=[0., 7200.], **fields)
    manifest = {"layout": "exact-source-hours-and-Bay-join-nodes", "hour_indices": [0, 2],
                "source_clock": (np.arange(337)*3600.).tolist(), "bay_geometry_node_indices": [0, 1],
                "geometry": {name: {"sha256": C.REVIEW.sha(folder/name), "bytes": (folder/name).stat().st_size}
                             for name in ["coast.json", "bay.json"]},
                "fields": {path.name: {"sha256": C.REVIEW.sha(path), "bytes": path.stat().st_size}}}
    (folder/"manifest.json").write_text(json.dumps(manifest))
    return manifest


def test_unretained_hour_or_neighbor_is_rejected_instead_of_filled(tmp_path):
    fixture_inputs(tmp_path)
    audit = C.CompactAudit(tmp_path)
    np.testing.assert_array_equal(audit.fields(0, 0)[0], [2, 3, 4])
    np.testing.assert_array_equal(audit.fields(2, 0)[3], [2, 3])
    with pytest.raises(ValueError, match="not retained"):
        audit.fields(1, 0)
    with pytest.raises(ValueError, match="not retained"):
        audit.fields(0, .5)


def test_omitted_bay_donor_is_rejected(tmp_path):
    manifest = fixture_inputs(tmp_path)
    manifest["bay_geometry_node_indices"] = [0]
    (tmp_path/"manifest.json").write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="exactly equal"):
        C.CompactAudit(tmp_path)
