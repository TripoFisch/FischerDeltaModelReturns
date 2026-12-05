"""Exact selected-hour inputs for the independent cubic physical audit.

This adapter never fabricates full-grid values. It retains full geometry and
only the donor Bay nodes used by the join operator, with explicit source indices.
Public replay proves the retained-input arithmetic; the original large archive
is still required to independently verify the extraction against source bytes.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
from pathlib import Path

import numpy as np

PATH = Path(__file__).resolve().parents[1]/"coastal_join_cubic/independent_audit.py"
SPEC = importlib.util.spec_from_file_location("compact_independent_cubic_review", PATH)
REVIEW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REVIEW)
COAST = ["coast_raw_level", "coast_raw_u", "coast_raw_v", "coast_control_u", "coast_control_v"]
BAY = ["bay_control_level", "bay_control_u", "bay_control_v"]


def export_inputs(source, out, selected_hour_indices):
    source, out = Path(source), Path(out)
    out.mkdir(parents=True, exist_ok=False)
    series = source/"results/fields-h2/series.npz"
    geometry = series.parent/"branches/control/geometry"
    geo, bay = (json.loads((geometry/name).read_text()) for name in ["coast.json", "bay.json"])
    audit = REVIEW.Audit.__new__(REVIEW.Audit)
    audit.initialize_geometry(geo, bay)
    bay_nodes = np.unique(audit.bay_edges)
    indices = np.asarray(selected_hour_indices)
    if indices.ndim != 1 or not len(indices) or not np.issubdtype(indices.dtype, np.integer) or not np.array_equal(indices, np.unique(indices)):
        raise ValueError("Explicit sorted unique integer source hours required")
    with np.load(series) as arrays:
        clock = arrays["t"]
        if len(clock) != 337 or not np.all(np.diff(clock) == 3600) or indices.min() < 0 or indices.max() >= len(clock):
            raise ValueError("Original source clock changed or selected indices invalid")
        used = arrays["bay_used"]
        source_nodes = used[bay_nodes]
        fields = {key: arrays[key][indices] for key in COAST}
        fields.update({key: arrays[key][indices][:, source_nodes] for key in BAY})
    if not all(np.isfinite(value).all() for value in fields.values()):
        raise ValueError("Compact extraction cannot fill absent source fields")
    files = {}
    for first in range(0, len(indices), 42):
        at = slice(first, first+42)
        path = out/f"fields-{first:03d}.npz"
        np.savez_compressed(path, hour_indices=indices[at], t=clock[indices[at]],
                            **{key: value[at] for key, value in fields.items()})
        if path.stat().st_size >= 8_000_000:
            raise ValueError("Compact field chunk exceeds public evidence cap")
        files[path.name] = {"sha256": REVIEW.sha(path), "bytes": path.stat().st_size}
    for name in ["coast.json", "bay.json"]:
        shutil.copyfile(geometry/name, out/name)
    manifest = {
        "schema": 1, "layout": "exact-source-hours-and-Bay-join-nodes",
        "source": {"path": str(series), "sha256": REVIEW.sha(series)},
        "geometry": {name: {"sha256": REVIEW.sha(out/name), "bytes": (out/name).stat().st_size} for name in ["coast.json", "bay.json"]},
        "source_clock": clock.tolist(), "hour_indices": indices.tolist(),
        "bay_geometry_node_indices": bay_nodes.tolist(), "bay_source_node_indices": source_nodes.tolist(),
        "fields": files,
        "export_source_sha256": REVIEW.sha(__file__),
        "scope": "Exact selected original hours and only Bay join donor nodes, extracted through original bay_used. No missing or unretained values fabricated. This is input for physical postmortem arithmetic, not an optimizer or observational admission.",
    }
    REVIEW.write(out/"manifest.json", manifest)
    return manifest


class CompactAudit(REVIEW.Audit):
    def __init__(self, folder):
        self.folder = Path(folder)
        self.manifest = json.loads((self.folder/"manifest.json").read_text())
        if self.manifest["layout"] != "exact-source-hours-and-Bay-join-nodes":
            raise ValueError("Unknown compact audit input schema")
        for name, item in {**self.manifest["geometry"], **self.manifest["fields"]}.items():
            path = self.folder/name
            if Path(name).name != name or REVIEW.sha(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
                raise ValueError("Compact physical input identity changed")
        geo, bay = (json.loads((self.folder/name).read_text()) for name in ["coast.json", "bay.json"])
        self.initialize_geometry(geo, bay)
        nodes = np.asarray(self.manifest["bay_geometry_node_indices"], int)
        if not np.array_equal(nodes, np.unique(self.bay_edges)):
            raise ValueError("Compact Bay coverage must exactly equal the original join nodes")
        self.original_bay_edges = self.bay_edges.copy()
        self.bay_edges = np.searchsorted(nodes, self.bay_edges)
        self.bay_bed = self.bay_bed[nodes]
        chunks = []
        for name in self.manifest["fields"]:
            with np.load(self.folder/name) as arrays:
                chunks.append({key: arrays[key] for key in ["hour_indices", "t", *COAST, *BAY]})
        self.values = {key: np.concatenate([chunk[key] for chunk in chunks]) for key in chunks[0]}
        indices = self.values["hour_indices"]
        self.clock = np.asarray(self.manifest["source_clock"], float)
        if (len(self.clock) != 337 or not np.all(np.diff(self.clock) == 3600)
                or not np.array_equal(indices, self.manifest["hour_indices"])
                or not np.array_equal(indices, np.unique(indices)) or indices.min() < 0 or indices.max() >= len(self.clock)
                or not np.array_equal(self.values["t"], self.clock[indices])):
            raise ValueError("Compact input clock changed or duplicated")
        for key in COAST+BAY:
            shape = (len(indices), len(self.bed) if key in COAST else len(nodes))
            if self.values[key].shape != shape or not np.isfinite(self.values[key]).all():
                raise ValueError("Explicit complete finite retained fields required")
        self.hour_to_row = {int(index): row for row, index in enumerate(indices)}

    def fields(self, index, fraction):
        if index not in self.hour_to_row or not 0 <= fraction <= 1 or (fraction and index+1 not in self.hour_to_row):
            raise ValueError("Requested hour or interpolation neighbor was not retained")

        def value(name):
            left = np.asarray(self.values[name][self.hour_to_row[index]], float)
            return left if not fraction else (1-fraction)*left+fraction*np.asarray(self.values[name][self.hour_to_row[index+1]], float)

        h = self.bed+value("coast_raw_level")
        u = np.column_stack([value("coast_raw_u"), value("coast_raw_v")])
        control = np.column_stack([value("coast_control_u"), value("coast_control_v")])
        bh = self.bay_bed+value("bay_control_level")
        bu = np.column_stack([value("bay_control_u"), value("bay_control_v")])
        if min(h.min(), bh.min()) < .1:
            raise ValueError("Retained physical audit support must remain fully wet")
        return h, u, control, bh, bu


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--hours", type=int, nargs="+", required=True)
    args = parser.parse_args()
    result = export_inputs(args.source, args.out, args.hours)
    print(json.dumps({"hours": len(result["hour_indices"]), "field_parts": len(result["fields"]),
                      "source_sha256": result["source"]["sha256"]}), flush=True)
