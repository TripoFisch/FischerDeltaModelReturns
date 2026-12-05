"""Lossless scored-sample compaction of the retained full public attempt.

Keep one exact model vector per scored point/hour, both masks/observation
histories, and all raw acquisition evidence. Unsupported model samples cannot
contribute to any declared panel, including its adjacent-supported time means.
"""
from __future__ import annotations

import argparse
import json
import shutil
import tarfile
from pathlib import Path

import controls as c
import numpy as np
from reproduce import pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    prior = root/"public-controls-n1/payload"
    stage = out/"payload"
    stage.mkdir()

    def copy(source, relative):
        target = stage/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)

    for path in sorted(prior.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(prior)
        if relative.as_posix() == "manifest.json" or any(x in relative.parts for x in ["legacy-pairs", "restored-pairs"]):
            continue
        copy(path, relative)
    for name in ["reproduce.py", "compact_public.py"]:
        copy(Path(__file__).with_name(name), Path("source/tools/validation/coastal_current_contest")/name)
    audit = Path("/srv/fdmr-compute/research/coastal-join-dye-20261205l")
    for name in ["current-controls-n2-independent-audit.json", "audit_current_controls.py"]:
        copy(audit/name, Path("independent-review")/name)
    old, new = pairs(prior/"controls/legacy-pairs"), pairs(prior/"controls/restored-pairs")
    it = c.unique(old["t"], new["t"], .01)
    union = new["mask"].copy()
    union[it] |= old["mask"]
    model_keys = [key for key in new if key.startswith("model_")]
    for key in model_keys:
        if not np.array_equal(old[key][old["mask"]], new[key][it][old["mask"]]):
            raise ValueError("Model samples differ; cannot deduplicate them losslessly")
    shared = stage/"controls/shared"
    shared.mkdir()
    np.savez_compressed(shared/"locations.npz", **{k: v for k, v in new.items()
                                                  if k not in model_keys and k not in ["mask", "observation", "repeat24h"]})
    row, col = np.nonzero(union)
    for start in range(0, len(row), 32000):
        rr, cc = row[start:start+32000], col[start:start+32000]
        np.savez_compressed(shared/f"models-{start:06d}.npz", row=rr.astype(np.int32), col=cc.astype(np.int32),
                            **{key: new[key][rr, cc] for key in model_keys})
    for name, data in [("legacy-pairs", old), ("restored-pairs", new)]:
        folder = stage/"controls"/name
        folder.mkdir()
        np.savez_compressed(folder/"times.npz", t=data["t"])
        rr, cc = np.nonzero(data["mask"])
        for start in range(0, len(rr), 32000):
            ii, jj = rr[start:start+32000], cc[start:start+32000]
            np.savez_compressed(folder/f"observations-{start:06d}.npz", row=ii.astype(np.int32), col=jj.astype(np.int32),
                                observation=data["observation"][ii, jj], repeat24h=data["repeat24h"][ii, jj])
    description = {
        "prior_manifest_sha256": c.sha(root/"public-controls-n1/manifest.json"),
        "prior_payload_bytes": sum(p.stat().st_size for p in prior.rglob("*") if p.is_file() and "__pycache__" not in p.parts),
        "shared_model_scored_point_hours": int(union.sum()), "legacy_point_hours": int(old["mask"].sum()),
        "restored_point_hours": int(new["mask"].sum()), "identical_legacy_model_samples": True,
        "policy": "Full precision, exact duplicate controls stored once; old/new observations and masks distinct. Unscored model samples dropped. Adjacent-hour means require allthree observation masks, so every contributing model knot is retained. Raw measurement replies and normalized fullprovider arrays remain intact. Original full186MB bundle stays on compute."
    }
    c.write(stage/"compaction.json", description)
    payload = {p.relative_to(stage).as_posix(): {"sha256": c.sha(p), "bytes": p.stat().st_size}
               for p in sorted(stage.rglob("*")) if p.is_file()}
    groups, group, size = [], [], 0
    for name, item in payload.items():
        if item["bytes"] >= 7_600_000:
            raise ValueError("Payload item too large: "+name)
        if group and size+item["bytes"] > 7_600_000:
            groups.append(group)
            group, size = [], 0
        group.append(name)
        size += item["bytes"]
    if group:
        groups.append(group)
    archives = {}
    for i, members in enumerate(groups, 1):
        path = out/f"matched-evidence-{i:02d}.tar.gz"
        with tarfile.open(path, "w:gz", compresslevel=6) as archive:
            for member in members:
                archive.add(stage/member, arcname=member, recursive=False)
        if path.stat().st_size >= 8_000_000:
            raise ValueError("Public archive too large")
        archives[path.name] = {"sha256": c.sha(path), "bytes": path.stat().st_size, "members": members}
    manifest = {"schema": 1, "layout": "shared-scored-samples-v1", "payload": payload, "archives": archives,
                "results_sha256": c.sha(stage/"controls/results.json"), "compaction": description,
                "coverage": "Every scored control sample and observation/mask; all rawprovider replies; full normalized384h-request history; every score panel and prior failure/superseded receipt. Model source archives stay hash-bound on compute; this is score/decoder reproduction, not model re-execution or as-issued forecast validation."}
    c.write(out/"manifest.json", manifest)
    shutil.copyfile(out/"manifest.json", stage/"manifest.json")
    shutil.copyfile(stage/"controls/results.json", out/"results.json")
    print(json.dumps({"payload_files": len(payload), "archives": len(archives), "archive_bytes": sum(v["bytes"] for v in archives.values()),
                      "manifest_sha256": c.sha(out/"manifest.json")}), flush=True)


if __name__ == "__main__":
    main()
