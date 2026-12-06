"""Verify frozen evidence and rerun the offline provider-domain audit."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    package = Path(__file__).resolve().parent
    ev = package / "evidence"
    manifest = json.loads((package / "manifest.json").read_text())
    for name, expected in manifest["files"].items():
        path = package / name
        assert path.stat().st_size == expected["bytes"] and sha(path) == expected["sha256"], name
    source = json.loads((ev / "source-receipt.json").read_text())
    with tempfile.TemporaryDirectory(prefix="fdmr-regional-domain-") as folder:
        root = Path(folder)
        with tarfile.open(ev / source["source_archive"]) as archive:
            archive.extractall(root, filter="data")
        inputs = root / "input"
        inputs.mkdir()
        raw = b"".join((ev / name).read_bytes() for name in source["provider_snapshot"]["parts"])
        assert hashlib.sha256(raw).hexdigest() == source["provider_snapshot"]["sha256"]
        snapshot = inputs / "snapshot.tar.gz"
        snapshot.write_bytes(raw)
        with tarfile.open(snapshot) as archive:
            archive.extractall(inputs / "cache-snapshot", filter="data")
        shutil.copyfile(ev / source["static_mask"], inputs / source["static_mask"])
        env = {**os.environ, "PYTHONPATH": str(root / "source/python"),
               "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
        result = inputs / "candidate-local-final"
        subprocess.run([sys.executable, str(package / "audit.py"), str(inputs),
                        str(root / "source/regions/rhine-meuse"), str(result)], env=env, check=True)
        got = json.loads((result / "receipt.json").read_text())
        expected = json.loads((ev / "geometry-field-audit.json").read_text())
        for side in ("before", "after"):
            for key, value in expected[side].items():
                assert abs(got[side][key] - value) < 1e-7, (side, key)
        for key in ("point_checks", "hours", "before_nonfinite_node_hours", "after_nonfinite_node_hours",
                    "common_supported_node_fields_bitwise_equal", "masked_provider_centres_inside_mesh"):
            assert got[key] == expected[key], key
        # Replay the later status-only geometry finding with its own frozen source.
        with tarfile.open(ev / "handoff-status-source.tar.gz") as archive:
            archive.extractall(root / "source", filter="data")
        for name in ("rhine-meuse-geometry-tidal.json", "rhine-meuse-geometry-sea.json"):
            shutil.copyfile(ev / name, inputs / name)
        handoff = root / "handoff.json"
        subprocess.run([sys.executable, str(package / "handoff_audit.py"), str(inputs), str(handoff)], env=env, check=True,
                       stdout=subprocess.DEVNULL)
        got = json.loads(handoff.read_text())
        expected = json.loads((ev / "handoff-audit.json").read_text())
        for key in ("before", "after", "same_cut_channels", "gaps"):
            assert got[key] == expected[key], key
    print(f"Verified {len(manifest['files'])} files; full 169-hour domain/field and unsupported-handoff audits reproduced.")


if __name__ == "__main__":
    main()
