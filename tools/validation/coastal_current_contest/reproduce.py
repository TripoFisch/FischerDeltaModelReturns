"""Recompute public current panels and radar decoding without network/model files.

Run after extracting all evidence parts into one empty directory:
  python source/tools/validation/coastal_current_contest/reproduce.py .
Requires Python 3.11+, NumPy and SciPy. No native model or remote access used.
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path

import controls as c
import numpy as np


def pairs(folder):
    result = c.arrays(folder/"locations.npz")
    chunks = [c.arrays(p) for p in sorted(folder.glob("hours-*.npz"))]
    for key in chunks[0]:
        result[key] = np.concatenate([part[key] for part in chunks])
    return result


def compact_pairs(root, cohort):
    shared = c.arrays(root/"controls/shared/locations.npz")
    times = c.arrays(root/"controls"/cohort/"times.npz")["t"]
    indices = c.unique(times, shared["t"], .01)
    shape = (len(shared["t"]), len(shared["lat"]))
    models = {}
    for path in sorted((root/"controls/shared").glob("models-*.npz")):
        chunk = c.arrays(path)
        for key in chunk:
            if key.startswith("model_"):
                models.setdefault(key, np.full(shape, np.nan, complex))[chunk["row"], chunk["col"]] = chunk[key]
    data = {k: v for k, v in shared.items() if k != "t"}
    data.update(t=times, **{k: v[indices] for k, v in models.items()})
    data.update(mask=np.zeros((len(times), shape[1]), bool), observation=np.full((len(times), shape[1]), np.nan, complex),
                repeat24h=np.full((len(times), shape[1]), np.nan, complex))
    for path in sorted((root/"controls"/cohort).glob("observations-*.npz")):
        chunk = c.arrays(path)
        at = (chunk["row"], chunk["col"])
        data["mask"][at] = True
        data["observation"][at] = chunk["observation"]
        data["repeat24h"][at] = chunk["repeat24h"]
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    manifest = json.loads((root/"manifest.json").read_text())
    for path, item in manifest["payload"].items():
        if c.sha(root/path) != item["sha256"]:
            raise ValueError("Evidence hash mismatch: "+path)
    results = json.loads((root/"controls/results.json").read_text())
    comparison = json.loads((root/"source/tools/validation/coastal_currents/plan.json").read_text())
    checks, maximum = 0, 0.
    for name in ["legacy", "restored_provider"]:
        folder = "legacy-pairs" if name == "legacy" else "restored-pairs"
        data = compact_pairs(root, folder) if manifest.get("layout") == "shared-scored-samples-v1" else pairs(root/"controls"/folder)
        actual = c.panels(data, comparison)
        n, error = c.compare(results[name], actual)
        checks += n
        maximum = max(error, maximum)
    # Decode every retained provider response using the exact acquisition parser.
    # Joining disjoint hourly chunks is deterministic and needs no network.
    sys.path.insert(0, str(root/"acquisition-source/python"))
    from fdmr_adapters import hfradar
    requests = json.loads((root/"acquisition/requests.json").read_text())
    normalized = c.arrays(root/"acquisition/normalized.npz")
    rows = []
    for request in requests:
        if not request["success"]:
            continue
        payload = gzip.decompress((root/"acquisition"/request["file"]).read_bytes())
        if c.hashlib.sha256(payload).hexdigest() != request["sha256"]:
            raise ValueError("Uncompressed response hash mismatch")
        rows.append(hfradar.parse_nc(payload, provider="ndbc_ncss"))
    for row in rows:
        np.testing.assert_array_equal(row.lat, normalized["lat"])
        np.testing.assert_array_equal(row.lon, normalized["lon"])
    for key in ["t", "u", "v"]:
        np.testing.assert_array_equal(np.concatenate([getattr(row, key) for row in rows]), normalized[key])
    for key in rows[0].quality:
        np.testing.assert_array_equal(np.concatenate([row.quality[key] for row in rows]), normalized["qc_"+key])
    print(json.dumps({"pass": True, "payload_files": len(manifest["payload"]), "recomputed_scalars": checks,
                      "maximum_absolute_error": maximum, "decoded_provider_responses": len(rows),
                      "network_used": False, "model_fields_used": False}), flush=True)


if __name__ == "__main__":
    main()
