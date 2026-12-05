"""Verify a recovered raw QUAL control, then extract fixed matched traces."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import time

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[2]
TABLES = ("SCALAR", "NODE_CONCENTRATION", "RESERVOIR_CONCENTRATION", "OUTPUT_CHANNEL", "OUTPUT_RESERVOIR")


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def stamp(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.tzinfo is None or t.utcoffset().total_seconds() or t.microsecond:
        raise ValueError("whole-second UTC required")
    return int(t.timestamp())


def canonical_table(rows, key, root):
    """Canonicalize only relocated paths; never erase different forcing bytes."""
    result = []
    for row in rows:
        row = dict(row)
        if "FILE" in row and row["FILE"].lower() != "constant":
            if key.startswith("OUTPUT_"):
                row["FILE"] = Path(row["FILE"]).name
            else:
                file = Path(row["FILE"])
                file = root / file.name if root is not None else file
                row["FILE"] = "sha256:" + sha(file)
        result.append(row)
    return sorted(result, key=lambda row: json.dumps(row, sort_keys=True))


def h5_equal(original, relocated):
    """Chunk every original dataset; only operating-rule FILE relocation may differ."""
    import h5py
    excluded = "hydro/input/oprule_time_series"
    with h5py.File(original, "r") as a, h5py.File(relocated, "r") as b:
        names_a, names_b = [], []
        a.visit(names_a.append)
        b.visit(names_b.append)
        if names_a != names_b:
            raise ValueError("HYDRO object names differ")
        checked = []
        for name in [""] + names_a:
            x, y = a[name or "/"], b[name or "/"]
            if set(x.attrs) != set(y.attrs) or any(not np.array_equal(x.attrs[k], y.attrs[k]) for k in x.attrs):
                raise ValueError(f"HYDRO attributes differ: {name}")
            if not isinstance(x, h5py.Dataset):
                continue
            if x.shape != y.shape:
                raise ValueError(f"HYDRO shape differs: {name}")
            if name == excluded:
                if x.dtype.names != y.dtype.names:
                    raise ValueError("operating rule columns differ")
                for field in x.dtype.names:
                    if field.lower() != "file" and not np.array_equal(x[field], y[field]):
                        raise ValueError(f"operating rule semantics differ: {field}")
                # FILE byte hashes are checked independently through the package manifest.
                checked.append({"path": name, "check": "non-FILE columns and attributes exact; FILE relocation separately hashed"})
                continue
            if x.dtype != y.dtype:
                raise ValueError(f"HYDRO dtype differs: {name}")
            if not x.shape:
                equal = x[()].tobytes() == y[()].tobytes()
            else:
                equal = all(x[start:start+256].tobytes() == y[start:start+256].tobytes()
                            for start in range(0, len(x), 256))
            if not equal:
                raise ValueError(f"HYDRO dataset differs: {name}")
            checked.append({"path": name, "shape": list(x.shape), "check": "exact bytes"})
    return checked


def parse_dss(text, n):
    lines = text.splitlines()
    if not lines or len(lines[0].split()) != 4:
        raise ValueError("invalid DSS header")
    unit, kind, count, status = lines[0].split()
    if int(status) != 0 or int(count) != n:
        raise ValueError(f"DSS read failed/count mismatch: {lines[0]}")
    if unit.upper() not in ("UMHOS/CM", "US/CM") or kind.upper() != "INST-VAL":
        raise ValueError(f"incompatible DSS EC unit/type: {lines[0]}")
    values = np.array([float(line) for line in lines[1:] if line.strip()])
    if len(values) != n or not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("missing, negative or incomplete QUAL output")
    return values, {"unit": unit, "type": kind, "count": n, "status": int(status)}


def read_dss(tool, file, path, first, n):
    from fdmr_plugins.dsm2.dss import label
    if not Path(file).is_file():
        raise ValueError("refuse DSS open on absent file")
    date, clock = label(first)
    call = [str(tool), "read", str(file), path, date, clock, str(n)]
    output = subprocess.run(call, capture_output=True, text=True, check=True)
    values, receipt = parse_dss(output.stdout, n)
    receipt.update({"path": path, "first_utc": first, "first_dss": [date, clock], "stdout_sha256": hashlib.sha256(output.stdout.encode()).hexdigest()})
    return values, receipt


def causal_baselines(times, origin, observations):
    """Only exact prior slots for periodic/mean controls; never consume future data."""
    past = {int(t): float(v) for t, v in observations if t <= origin and np.isfinite(v) and v >= 0}
    newest = max(past, default=None)
    persistence = past[newest] if newest is not None and origin-newest <= 7200 else np.nan
    window = np.array([past.get(int(t), np.nan) for t in range(origin-99*900, origin+1, 900)])
    kept = np.isfinite(window)
    mean = float(window[kept].mean()) if kept.sum() >= 50 else np.nan
    mapped = origin-86400+((np.asarray(times)-origin-1) % 86400)+1
    repeated = np.array([past.get(int(t), np.nan) for t in mapped])
    return {"persistence": np.full(len(times), persistence), "preceding_25h_mean": np.full(len(times), mean),
            "previous_24h_repeat": repeated}, {
        "latest_available_utc": newest, "latest_age_s": origin-newest if newest is not None else None,
        "mean_valid_slots": int(kept.sum()), "mean_required_slots": 50,
        "repeat_prior_valid_slots": sum(t in past for t in range(origin-95*900, origin+1, 900)),
        "future_rows_ignored": sum(t > origin for t, _ in observations)}


def compatibility(args, plan):
    from fdmr_plugins.dsm2 import driver, output, qual_driver as qd
    from fdmr_runner import assimilation as a, delta
    expected = plan["reference"]
    if args.qual.stat().st_size != expected["bytes"] or sha(args.qual) != expected["sha256"]:
        raise ValueError("recovered QUAL identity differs")
    manifest = json.loads((args.package/"manifest.json").read_text())
    material = json.loads((args.frozen/"materialization.json").read_text())
    if sha(args.package/"manifest.json") != material["package_manifest_sha256"]:
        raise ValueError("package/materialization linkage differs")
    if manifest["source_run_root"] != expected["original_run"]:
        raise ValueError("portable closure belongs to another run")
    verified = {}
    # Source closure includes original HYDRO and the immutable concentrations.
    for key, value in manifest["files"].items():
        file = args.package/key
        if sha(file) != value["sha256"] or file.stat().st_size != value["bytes"]:
            raise ValueError(f"package file changed: {key}")
        verified[str(file)] = value["sha256"]
    for key, value in material["files"].items():
        file = args.frozen/key
        if sha(file) != value["sha256"] or file.stat().st_size != value["bytes"]:
            raise ValueError(f"materialized file changed: {key}")
        verified[str(file)] = value["sha256"]
    original = driver.read(args.closure/"output/qual_ec_echo_hist_fc_mss.inp")
    main = args.frozen/"run/qual_ec.inp"
    frozen = driver.read(main)
    counts = {}
    for key in TABLES:
        one = canonical_table(original.rows(key), key, args.closure)
        two = canonical_table(frozen.rows(key), key, None)
        if one != two:
            raise ValueError(f"resolved QUAL input table differs: {key}")
        counts[key] = len(one)
    if original.scalar("init_conc") != "0.0" or original.scalar("run_start_date") != "04AUG2026" or original.scalar("run_start_time") != "0000":
        raise ValueError("initial QUAL clock/state differs")
    log = (args.closure/"qual_ec.log").read_text()
    hydro_path = manifest["retired_run_root"]+"/output/hist_fc_mss.h5"
    if hydro_path not in log or "Normal program end." not in log or "Starting DSM2-Qual run at time: 03AUG2026 2400" not in log:
        raise ValueError("original QUAL log does not link declared HYDRO/clock/normal completion")
    hydraulics = h5_equal(args.package/"hydro.h5", output.tidefile(args.frozen/"run"))
    # Verify every relocated operating-rule FILE against original package receipts.
    for row in manifest["operating_rewrites"]:
        after = args.frozen/row["after"] if row["after"] != "constant" else None
        if after is not None and sha(after) != manifest["files"][row["after"]]["sha256"]:
            raise ValueError("operating rule source bytes differ")
    grid = qd.grid(output.tidefile(args.frozen/"run"))
    cfg = delta.load(args.frozen/"region")
    entries = a.settings(cfg)["held_out"]
    points, entries, missing = a.points(entries, grid, main)
    if missing or [p[0] for p in points] != plan["stations"]:
        raise ValueError("station names/order changed")
    mapped = []
    for entry, point in zip(entries, points):
        channel, distance = grid.channel_ids[point[1]], point[2]/.3048
        candidates = []
        for row in original.rows("OUTPUT_CHANNEL"):
            if row["VARIABLE"].lower() != "ec" or int(row["CHAN_NO"]) != channel:
                continue
            d = grid.lengths_ft[point[1]] if row["DISTANCE"].lower() == "length" else float(row["DISTANCE"])
            if abs(d-distance) <= 1e-7:
                if row["INTERVAL"].upper() != "15MIN" or row["PERIOD_OP"].lower() != "inst":
                    raise ValueError("station temporal operator differs")
                candidates.append(row["NAME"])
        choice = entry.get("output", entry["site"])
        if choice not in candidates:
            # Bacon Island's official output alias is BAC, not CDEC OBI.
            choice = "BAC" if entry["site"] == "OBI" and "BAC" in candidates else None
        if choice is None:
            raise ValueError(f"no independently specified exact station: {entry}")
        mapped.append({"name": point[0], "site": entry["site"], "channel": int(channel), "distance_ft": float(distance),
                       "length_ft": float(grid.lengths_ft[point[1]]), "output": choice, "aliases": sorted(candidates),
                       "operator": "instantaneous15MIN; shared DWR channel/distance; physical depth representativeness not established"})
    return {"passed": True, "qual_sha256": sha(args.qual), "source_run": manifest["source_run_root"],
            "retired_run_root": manifest["retired_run_root"], "scalars": original.rows("SCALAR"),
            "table_counts": counts, "hydro_datasets": hydraulics, "mapping": mapped,
            "verified_files": verified, "log_normal_end": True,
            "scope": "Same recovered input closure and original archived HYDRO history; raw QUAL versus our archived-water transport is a matched implementation comparison. Own water also changes geometry/history. Existing run receipts are not cryptographic execution attestation.",
            "log_note": "Original log contains unavailable SZIP filter diagnostics; DSS file completed normally and each requested series/status is verified."}, entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("frozen", "package", "closure", "qual", "attribution", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    parser.add_argument("--plan", type=Path, default=HERE/"plan.json")
    args = parser.parse_args()
    started = time.process_time()
    args.out.mkdir(parents=True, exist_ok=True)
    if (args.out/"declaration.json").exists():
        raise ValueError("use a fresh output directory; do not silently mix extraction revisions")
    plan = json.loads(args.plan.read_text())
    audit, entries = compatibility(args, plan)
    save(args.out/"compatibility.json", audit)
    print("Compatibility gates passed", flush=True)
    files = {str(p): sha(p) for p in sorted(args.closure.rglob("*")) if p.is_file()}
    files.update(audit["verified_files"])
    files.update({str(p): sha(p) for p in [args.qual, args.plan, Path(__file__), args.attribution/"declaration.json"]})
    for package in ("fdmr_plugins", "fdmr_runner", "fdmr_adapters", "fdmr_store"):
        files.update({str(p): sha(p) for p in (CODE/"python"/package).rglob("*.py")})
    files.update({str(p): sha(p) for p in [Path(importlib.util.find_spec("fdmr_py").origin), args.frozen/"runtime/dsstool", args.frozen/"runtime/dsstool.bin"]})
    prior = json.loads((args.attribution/"declaration.json").read_text())
    for event in plan["events"]:
        for suffix in (".json", ".npz"):
            file = args.attribution/(event["name"]+suffix)
            files[str(file)] = sha(file)
    declaration = {"plan": plan, "sha256": files, "compatibility_sha256": sha(args.out/"compatibility.json"),
                   "prior_attribution_signature": digest(prior)}
    signature = digest(declaration)
    save(args.out/"declaration.json", declaration)
    db = sqlite3.connect((args.frozen/"gauges.sqlite").as_uri()+"?mode=ro&immutable=1", uri=True)
    import tomllib
    output_a = tomllib.loads((args.frozen/"region/dsm2.toml").read_text())["output_a"].replace("HYDRO", "QUAL")
    for event in plan["events"]:
        name, origin, end = event["name"], stamp(event["origin"]), stamp(event["end"])
        receipt = json.loads((args.attribution/(name+".json")).read_text())
        if receipt["signature"] != digest(prior) or receipt["trace_sha256"] != files[str(args.attribution/(name+".npz"))]:
            raise ValueError("prior trace/receipt signature mismatch")
        if not receipt["ec_free_pointwise_parity"] or not receipt["observations_equal"]:
            raise ValueError("prior reference parity gate failed")
        with np.load(args.attribution/(name+".npz")) as old:
            arrays = {key: old[key].copy() for key in ("times", "observed", "archive_prescribed", "ec_free", "archive_flow", "boundary_source")}
        times = arrays["times"]
        if not np.array_equal(times, np.arange(origin+900, end+1, 900)):
            raise ValueError("trace time axis differs")
        dss_receipts, baseline_receipts, qual, baselines = [], [], [], []
        for entry, mapping in zip(entries, audit["mapping"]):
            path = f"/{output_a}/{mapping['output']}/EC//15MIN/HIST_FC_MSS+FROM-ALL/"
            values, dss_receipt = read_dss(args.frozen/"runtime/dsstool", args.qual, path, int(times[0]), len(times))
            aliases = []
            for alias in mapping["aliases"]:
                if alias != mapping["output"]:
                    alternate, alias_receipt = read_dss(args.frozen/"runtime/dsstool", args.qual,
                        f"/{output_a}/{alias}/EC//15MIN/HIST_FC_MSS+FROM-ALL/", int(times[0]), len(times))
                    if not np.array_equal(alternate, values):
                        raise ValueError("collocated QUAL aliases disagree")
                    aliases.append(alias_receipt)
            dss_receipts.append({**dss_receipt, "equal_aliases": aliases})
            qual.append(values)
            rows = db.execute("SELECT o.t,o.value FROM obs o JOIN series s ON s.id=o.series_id "
                "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<=? ORDER BY o.t",
                (entry["source"], entry["site"], entry["parameter"], origin-25*3600, origin)).fetchall()
            rows = [(t, float(v)) for t,v in rows if v is not None]
            controls, detail = causal_baselines(times, origin, rows)
            baselines.append(controls)
            baseline_receipts.append({"station": entry["name"], **detail})
        arrays["raw_qual"] = np.column_stack(qual)
        for key in plan["panels"]["causal_baselines"][3:]:
            arrays[key] = np.column_stack([b[key] for b in baselines])
        for key in plan["panels"]["model_only"]:
            if not np.isfinite(arrays[key]).all() or (arrays[key] < 0).any():
                raise ValueError("invalid model trajectory; refuse selective support")
        np.savez_compressed(args.out/(name+".npz"), **arrays)
        save(args.out/(name+".json"), {"signature": signature, "event": event,
             "trace_sha256": sha(args.out/(name+".npz")), "dss": dss_receipts, "baselines": baseline_receipts})
        print(f"Extracted {name}: {len(times)}times x {len(entries)}stations", flush=True)
    db.close()
    for file, expected in files.items():
        if sha(file) != expected:
            raise ValueError(f"input/source changed during extraction: {file}")
    save(args.out/"complete.json", {"signature": signature, "cpu_s": time.process_time()-started, "compatibility_passed": True})
    print("Extraction complete; all source/input hashes unchanged", flush=True)


if __name__ == "__main__":
    main()
