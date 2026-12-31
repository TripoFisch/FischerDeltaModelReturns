"""Run an isolated copy of an issued cycle with optional cell rules.

All data are read-only. A new field file is created for every changed day.
Hard linking is opt-in and requires both trees to be treated as immutable.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from .cycle import Cycle, canonical_hash
from .reach import prescribed


def _digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _unchanged(source, target, link_unchanged):
    if link_unchanged:
        os.link(source, target)
    else:
        shutil.copyfile(source, target)


def _inventory(root):
    paths = set()
    for path in root.rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError("cycle must contain ordinary files only")
        if path.is_file():
            paths.add(path.relative_to(root))
    return paths


def _version_roots(source):
    yield Path(".")
    if (source / "versions").exists():
        for folder in sorted((source / "versions").iterdir()):
            if folder.is_dir():
                yield folder.relative_to(source)


def _execute(cycle, target, receipt, edits, link_unchanged):
    version = cycle.index.get("version")
    if "native_fields" in cycle.index:
        raise ValueError("start from the original issued index")
    metadata = cycle.contract()
    changed, written = [], set()
    fields = {}
    for reach in cycle.reaches.values():
        for (group, date), day in reach.days.items():
            key = (version, reach.id, group, date)
            path = day.path.relative_to(cycle.root)
            dest = target / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            rule = edits.pop(key, prescribed)
            data = reach.run_day(date, group, rule)
            before = _digest(day.path)
            after = hashlib.sha256(data).hexdigest()
            if before == after:
                _unchanged(day.path, dest, link_unchanged)
            else:
                if rule is prescribed:
                    raise ValueError(f"{path}: changed under the identity rule")
                with dest.open("xb") as handle:
                    handle.write(data)
                changed.append({"path": path.as_posix(), "control": before, "result": after})
            if _digest(dest) != after:
                raise ValueError(f"{path}: staged bytes failed verification")
            written.add(path)
            fields[path.as_posix()] = after
    if changed:
        metadata.update(mode="experimental-overlay", changed=changed)
    # Existing consumers ignore this additive index key. Compare every other
    # key and value, including model-version provenance and field support.
    index_path = target / "index.json"
    payload = {**cycle.index, "native_fields": metadata}
    with index_path.open("x", encoding="utf8") as file:
        json.dump(payload, file, separators=(",", ":"), allow_nan=False)
    restored = json.loads(index_path.read_text(encoding="utf8"))
    restored.pop("native_fields")
    original = canonical_hash(cycle.index)
    if canonical_hash(restored) != original:
        raise ValueError("staged index differs from the issued calculation")
    receipt.append({
        "version": version, "cycle": cycle.index["cycle"], "reaches": len(cycle.reaches),
        "connections": len(cycle.routes), "files": len(fields), "fields_sha256": canonical_hash(fields),
        "index_without_native_sha256": original, "native_sha256": canonical_hash(metadata), "changed": changed,
    })
    return written | {Path("index.json")}


def stage(source, destination, *, rules=None, link_unchanged=False):
    """Execute each stored sample of both the default and alternate versions.

    Rules map (version, reach, family, civil UTC date) to a Step callback.
    An unknown key fails the whole transaction. Preserve ancillary files
    byte-for-byte. Experimental outputs are for research only. Their graphs,
    forecasts and scores are still the original control's diagnostics.
    """
    source = Path(source).resolve(strict=True)
    destination = Path(destination).absolute()
    if destination.exists() or destination.is_symlink() or source in destination.resolve().parents:
        raise ValueError("a new destination outside the original cycle is required")
    edits, receipt = dict(rules or {}), []
    paths = _inventory(source)
    with TemporaryDirectory(dir=destination.parent) as scratch:
        root = Path(scratch) / "cycle"
        root.mkdir()
        parent = None
        versions = set()
        for rel in _version_roots(source):
            cycle = Cycle(source / rel)
            if parent is None:
                parent = cycle.index
            elif (cycle.index.get("version") != rel.name or
                  any(cycle.index.get(k) != parent.get(k)
                      for k in ("region", "now", "publication_token", "model_version"))):
                raise ValueError("version does not belong to this issue")
            version = cycle.index.get("version")
            if version in versions:
                raise ValueError("duplicate model version")
            versions.add(version)
            for p in _execute(cycle, root / rel, receipt, edits, link_unchanged):
                paths.remove(rel / p)
        if parent.get("versions") and versions != {item["id"] for item in parent["versions"]["list"]}:
            raise ValueError("version inventory differs from index")
        if edits:
            raise ValueError("replacement addresses an unavailable reach, day or version")
        auxiliary = {}
        for p in sorted(paths):
            if p.suffix == ".fdf":
                raise ValueError(f"field file not associated with a reach: {p}")
            (root / p).parent.mkdir(parents=True, exist_ok=True)
            _unchanged(source / p, root / p, link_unchanged)
            auxiliary[p.as_posix()] = _digest(source / p)
            if _digest(root / p) != auxiliary[p.as_posix()]:
                raise ValueError(f"{p}: changed ancillary file")
        root.rename(destination)
    return {"schema": 1, "versions": receipt, "other_files": len(auxiliary),
            "other_sha256": canonical_hash(auxiliary)}
