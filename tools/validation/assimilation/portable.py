"""Freeze and relocate the inputs actually read by the salinity experiment.

pack REGION RUN STORE PACKAGE [--dsstool TOOL --runtime-library LIB ...]
materialize PACKAGE DESTINATION

The package preserves source hashes and bytes. Materialization creates a new
run, flattens resolved QUAL tables, and changes only FILE references in the
copied operating-rule table. Neither operation modifies the original run.
This is a trusted research-input tool, not an archive extraction endpoint.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import sqlite3
import tempfile

import h5py
import numpy as np

QUAL_TABLES = ("SCALAR", "NODE_CONCENTRATION", "RESERVOIR_CONCENTRATION", "OUTPUT_CHANNEL", "OUTPUT_RESERVOIR")


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def regular(path):
    path = Path(path).absolute()
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"expected an ordinary input file: {path}")
    return path


def contained(root, name):
    path = root / name
    if Path(name).is_absolute() or ".." in Path(name).parts or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("package path escapes its root")
    return path


def copy_checked(source, target):
    source = regular(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    before = sha(source)
    shutil.copyfile(source, target)
    if sha(target) != before or sha(source) != before:
        raise ValueError(f"source changed while staging: {source}")
    return {"source": str(source), "sha256": before, "bytes": source.stat().st_size}


def render_tables(tables):
    """Render already-resolved rows without modifying values or layer choices."""
    blocks = []
    for name in QUAL_TABLES:
        rows = tables.get(name, [])
        if not rows:
            continue
        header = list(rows[0])
        if any(list(row) != header for row in rows):
            raise ValueError(f"inconsistent {name} columns")
        if any("#" in str(value) or "\n" in str(value) or "${" in str(value)
               for row in rows for value in row.values()):
            raise ValueError("unresolved variable or unsupported comment/newline in resolved QUAL data")
        blocks += [name, " ".join(header), *[" ".join(shlex.quote(str(row[k])) for k in header) for row in rows], "END", ""]
    return "\n".join(blocks)


def pack(region, run, store, destination, *, dsstool=None, runtime_libraries=(), runtime_notices=()):
    from fdmr_plugins.dsm2 import driver, inp, output

    region, run, store, destination = [Path(p).absolute() for p in (region, run, store, destination)]
    if destination.exists():
        raise FileExistsError(destination)
    regular(store)
    original_config = (run / "config.inp").read_text()
    original_root = inp.envvars(original_config)["STUDYDIR"]
    receipts = {}
    destination.mkdir(parents=True)
    # A retired live path is rebased only to the explicitly supplied frozen run.
    with tempfile.TemporaryDirectory(prefix=".resolve-", dir=destination) as temp:
        temp = Path(temp)
        (temp / "config.inp").write_text(original_config.replace(original_root, str(run)))
        resolved = {}
        inputs = None
        for main in ("qual_ec.inp", "hydro.inp"):
            if not (run / main).is_file():
                continue
            (temp / main).write_text((run / main).read_text().replace(original_root, str(run)))
            current = driver.read(temp / main)
            if main == "qual_ec.inp":
                inputs = current
            for source in current.files:
                original = run / source.name if source.parent == temp else source
                resolved[str(original)] = original
        if inputs is None:
            raise ValueError("no QUAL study")
        tables = {key: copy.deepcopy(inputs.rows(key)) for key in QUAL_TABLES}
        for index, source in enumerate(sorted(resolved.values())):
            name = f"original_inputs/{index:03d}-{source.name}"
            receipts[name] = copy_checked(source, destination / name)
        dss = {}

        def dependency(value):
            if value.lower() == "constant":
                return value
            value = value.replace(original_root, str(run))
            source = Path(value)
            if not source.is_absolute():
                source = run / source
            # No basename fallback: a wrong/missing reference must be investigated.
            regular(source)
            if str(source) not in dss:
                name = f"dss/{sha(source)[:16]}-{source.name}"
                dss[str(source)] = name
                receipts[name] = copy_checked(source, destination / name)
            return dss[str(source)]

        qual_rewrites = []
        for key in ("NODE_CONCENTRATION", "RESERVOIR_CONCENTRATION"):
            for row in tables[key]:
                before = row["FILE"]
                row["FILE"] = dependency(before)
                qual_rewrites.append({"table": key, "name": row["NAME"], "before": before, "after": row["FILE"]})
        hydro = output.tidefile(run)
        receipts["hydro.h5"] = copy_checked(hydro, destination / "hydro.h5")
        operating = []
        with h5py.File(hydro, "r") as h:
            for row in h["hydro/input/oprule_time_series"]:
                before = row["file"].decode().rstrip("\x00 ")
                operating.append({"name": row["name"].decode().rstrip("\x00 "),
                                  "before": before, "after": dependency(before)})
        # Store snapshots through SQLite's backup interface, without migrations.
        with sqlite3.connect(store.as_uri() + "?mode=ro", uri=True) as src:
            with sqlite3.connect(destination / "gauges.sqlite") as target:
                src.backup(target, pages=128)
                target.execute("PRAGMA journal_mode=DELETE")
        receipts["gauges.sqlite"] = {"source": str(store), "source_sha256": sha(store),
                                     "sha256": sha(destination / "gauges.sqlite"),
                                     "bytes": (destination / "gauges.sqlite").stat().st_size,
                                     "method": "sqlite-backup"}
        region_files = list(region.glob("*.toml"))
        region_files += list((region / "river_channels").glob("*.json")) + list((region / "ground").glob("*.json"))
        for source in sorted(region_files):
            name = "region/" + source.relative_to(region).as_posix()
            receipts[name] = copy_checked(source, destination / name)
        if dsstool is not None:
            receipts["runtime/dsstool.bin"] = copy_checked(dsstool, destination / "runtime/dsstool.bin")
            for source in runtime_libraries:
                source = Path(source)
                receipts["runtime/lib/" + source.name] = copy_checked(source.resolve(), destination / "runtime/lib" / source.name)
            for source in runtime_notices:
                source = Path(source)
                receipts["runtime/notices/" + source.name] = copy_checked(source, destination / "runtime/notices" / source.name)
        manifest = {"schema": 1, "kind": "salinity-input-closure", "source_run": run.name,
                    "source_run_root": str(run), "retired_run_root": original_root,
                    "qual_tables": tables, "qual_rewrites": qual_rewrites,
                    "operating_rewrites": operating, "files": receipts,
                    "interpretation": "Frozen supplied inputs; packaging does not establish as-issued forcing provenance"}
        (destination / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    verify(destination)
    return manifest


def verify(package):
    package = Path(package).absolute()
    manifest = json.loads(regular(package / "manifest.json").read_text())
    if manifest.get("schema") != 1 or manifest.get("kind") != "salinity-input-closure":
        raise ValueError("unsupported salinity package")
    for name, record in manifest["files"].items():
        path = regular(contained(package, name))
        if path.stat().st_size != record["bytes"] or sha(path) != record["sha256"]:
            raise ValueError(f"changed packaged input: {name}")
    return manifest


def materialize(package, destination, *, run_name="run"):
    from fdmr_plugins.dsm2 import driver

    package, destination = Path(package).absolute(), Path(destination).absolute()
    if Path(run_name).name != run_name or run_name in ("", ".", ".."):
        raise ValueError("run name must be a single directory name")
    manifest = verify(package)
    if destination.exists():
        raise FileExistsError(destination)
    destination.mkdir(parents=True)
    for name in manifest["files"]:
        if name.startswith(("dss/", "region/", "runtime/")) or name == "gauges.sqlite":
            copy_checked(package / name, destination / name)
    run = destination / run_name
    (run / "output").mkdir(parents=True)
    hydro = run / "output/hist_fc_mss.h5"
    copy_checked(package / "hydro.h5", hydro)
    tables = copy.deepcopy(manifest["qual_tables"])
    for key in ("NODE_CONCENTRATION", "RESERVOIR_CONCENTRATION"):
        for row in tables[key]:
            if row["FILE"].lower() != "constant":
                row["FILE"] = str(contained(destination, row["FILE"]))
    main = run / "qual_ec.inp"
    main.write_text(render_tables(tables))
    actual = driver.read(main)
    if any(actual.rows(key) != tables[key] for key in QUAL_TABLES):
        raise ValueError("flattened QUAL inputs changed their resolved semantics")
    (run / "config.inp").write_text("ENVVAR\nNAME VALUE\nDSM2MODIFIER hist_fc_mss\nEND\n")
    with h5py.File(hydro, "r+") as h:
        path = "hydro/input/oprule_time_series"
        ds = h[path]
        before, attributes = ds[:], dict(ds.attrs)
        if len(before) != len(manifest["operating_rewrites"]):
            raise ValueError("operating-rule table changed after packing")
        replacements = []
        for row, entry in zip(before, manifest["operating_rewrites"]):
            if row["file"].decode().rstrip("\x00 ") != entry["before"]:
                raise ValueError("operating-rule source reference mismatch")
            replacements.append(entry["after"] if entry["after"].lower() == "constant"
                                else str(contained(destination, entry["after"])))
        width = max(before.dtype.fields["file"][0].itemsize, max(map(len, replacements), default=0))
        dtype = np.dtype([(name, f"S{width}" if name == "file" else before.dtype.fields[name][0])
                          for name in before.dtype.names])
        after = np.empty(before.shape, dtype=dtype)
        for name in before.dtype.names:
            after[name] = replacements if name == "file" else before[name]
        del h[path]
        out = h.create_dataset(path, data=after)
        for key, value in attributes.items():
            out.attrs[key] = value
    if (destination / "runtime/dsstool.bin").exists():
        binary = destination / "runtime/dsstool.bin"
        binary.chmod(0o555)
        wrapper = destination / "runtime/dsstool"
        wrapper.write_text('#!/bin/sh\nbase=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)\n'
                           'export LD_LIBRARY_PATH="$base/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"\n'
                           'exec "$base/dsstool.bin" "$@"\n')
        wrapper.chmod(0o555)
    receipt = {"schema": 1, "package_manifest_sha256": sha(package / "manifest.json"),
               "run": str(run), "qual_semantic_equality": True,
               "hydraulic_changes": "Only hydro/input/oprule_time_series FILE references were relocated",
               "files": {p.relative_to(destination).as_posix(): {"sha256": sha(p), "bytes": p.stat().st_size}
                         for p in sorted(destination.rglob("*")) if p.is_file()}}
    (destination / "materialization.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    pack_parser = commands.add_parser("pack")
    for name in ("region", "run", "store", "destination"):
        pack_parser.add_argument(name, type=Path)
    pack_parser.add_argument("--dsstool", type=Path)
    pack_parser.add_argument("--runtime-library", action="append", type=Path, default=[])
    pack_parser.add_argument("--runtime-notice", action="append", type=Path, default=[])
    mat = commands.add_parser("materialize")
    mat.add_argument("package", type=Path)
    mat.add_argument("destination", type=Path)
    mat.add_argument("--run-name", default="run")
    args = p.parse_args()
    if args.command == "pack":
        result = pack(args.region, args.run, args.store, args.destination,
                      dsstool=args.dsstool, runtime_libraries=args.runtime_library, runtime_notices=args.runtime_notice)
        print(json.dumps({"files": len(result["files"]), "bytes": sum(r["bytes"] for r in result["files"].values())}))
    else:
        result = materialize(args.package, args.destination, run_name=args.run_name)
        print(json.dumps({"run": result["run"], "qual_semantic_equality": result["qual_semantic_equality"]}))
