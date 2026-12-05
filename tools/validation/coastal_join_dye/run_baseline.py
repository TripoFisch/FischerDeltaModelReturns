"""Eight bounded control replays with read-only support diagnostics; no candidate."""
from __future__ import annotations

import argparse
import concurrent.futures
import copy
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
LEDGER = ("in_water", "canal_in_water", "canal_exported", "network_to_sea", "mesh_to_sea",
          "exported", "diverted", "lost_at_join", "unsupported_at_join")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()]


def tree(path):
    return {p.relative_to(path).as_posix(): sha(p) for p in sorted(path.rglob("*")) if p.is_file()}


def original_rows(data):
    result = copy.deepcopy(data)
    for row in result:
        row.pop("dye_support", None)
        for mesh in row["meshes"]:
            mesh.pop("advection", None)
            mesh.get("diagnostics", {}).pop("coordinate_bits", None)
    return result


def origin(spec):
    """Exact fixed Bay pulse, using serialized triangle and physical mouth flag."""
    release = spec["release"]
    assert release["kind"] == "mesh" and release["reach"] == "bay"
    assert [m["id"] for m in spec["meshes"]] == ["bay", "coast"]
    g = spec["meshes"][0]["geometry"]
    x, y = release["x"], release["y"]
    matches = []
    # Native add_release consumes XY. The old optional triangle annotation can
    # predate serialized topology; never use it to move an unchanged release.
    for tri, (a, b, c) in enumerate(g["triangles"]):
        xa, ya, xb, yb, xc, yc = g["x"][a], g["y"][a], g["x"][b], g["y"][b], g["x"][c], g["y"][c]
        det = (yb-yc)*(xa-xc)+(xc-xb)*(ya-yc)
        if det == 0:
            continue
        w0 = ((yb-yc)*(x-xc)+(xc-xb)*(y-yc))/det
        w1 = ((yc-ya)*(x-xc)+(xa-xc)*(y-yc))/det
        weights = [w0, w1, 1-w0-w1]
        if all(math.isfinite(w) and w >= 0 for w in weights):
            matches.append((tri, weights))
    assert len(matches) == 1, "Fixed pulse must have unique supported containment"
    tri, weights = matches[0]
    assert g["mouth"]["inside"][tri] == "1"
    return {"release": release, "actual_triangle": tri, "declared_triangle": release["triangle"],
            "metadata_triangle_matches": release["triangle"] == tri, "weights": weights, "mouth_inside": True,
            "network_ids": [n["id"] for n in spec["networks"]], "mesh_ids": [m["id"] for m in spec["meshes"]]}


def extend_harness(path):
    source = path.read_text()
    replacements = [
        ('use serde_json::{Value, json};', 'use serde_json::{Value, json};\nmod support;\nuse support::{State, Support};'),
        ('"diagnostic_schema":3', '"diagnostic_schema":4'),
        ('    let mut previous=vec![false;parcels];',
         '    assert!(spec["support_initial_inside"]==true && track);\n    assert!(mesh_at["bay"]==0 && mesh_at["coast"]==1 && meshes.len()==2);\n    let mut support = Support::new(parcels, start);\n    let mut previous=vec![false;parcels];'),
        ('            now_areas.fill(0);',
         '            let mut supported = vec![State::Unknown; parcels];\n            now_areas.fill(0);'),
        ('for (v,_) in n.borrow().visits()', 'for (v,active) in n.borrow().visits()'),
        ('seen[k]=true;state[k]=false;ever_areas[k]|=v.ever;',
         'seen[k]=true;state[k]=false;ever_areas[k]|=v.ever;supported[k]=if active {State::Inside} else {State::Censored};'),
        ('ever_areas[k]|=v.ever;now_areas[k]=v.now;',
         'ever_areas[k]|=v.ever;now_areas[k]=v.now;supported[k]=if !open {State::Censored} else if i!=0 || v.now&1==0 {State::Outside} else {State::Inside};'),
        ('            if (t-start)%3600.0!=0.0 && t!=end {continue;}',
         '            support.observe(t, &supported);\n            if (t-start)%3600.0!=0.0 && t!=end {continue;}'),
        ('        let row=json!({"t":t,', '        let mut row=json!({"t":t,'),
        ('        writeln!(out,"{}",row).unwrap(); out.flush().unwrap();',
         '        row["dye_support"]=support.summary();\n        writeln!(out,"{}",row).unwrap(); out.flush().unwrap();\n        if t==end {fs::write(format!("{}.support.json", &args[2]), serde_json::to_vec(&support.final_tags()).unwrap()).unwrap();}'),
    ]
    for old, new in replacements:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    path.write_text(source)
    shutil.copyfile(HERE / "support.rs", path.with_name("support.rs"))


def audit(data, spec, tags):
    assert [r["hours"] for r in data] == list(range(1, 337))
    for row in data:
        assert row["t"] == spec["start"] + row["hours"]*3600
        assert row["released"] == 4096 and abs(row["accounted"]-4096) <= 1e-6
        assert all(math.isfinite(row[k]) and row[k] >= 0 for k in LEDGER)
        assert abs(sum(row[k] for k in LEDGER)-4096) <= 1e-6
        assert row["lost_at_join"] == row["unsupported_at_join"] == 0
        s = row["dye_support"]
        assert sum(s[k] for k in ("inside_supported", "outside_supported", "censored_terminal", "unknown_unseen")) == 4096
        assert s["samples"] == row["hours"]*12 and s["time"] == row["t"]
        outside = row["meshes"][0]["in_water"]-row["meshes"][0]["inside_mouth"]+row["meshes"][1]["in_water"]
        assert abs(s["outside_supported"]-outside) <= 1e-6
        exposure = sum(s[k] for k in ("sampled_inside_exposure_parcel_s", "sampled_outside_exposure_parcel_s", "unsupported_exposure_parcel_s"))
        assert abs(exposure-4096*row["hours"]*3600) <= 1e-6
        assert 0 <= s["first_detected_return"] <= s["first_detected_exit"] <= s["ever_supported_outside"] <= 4096
    final = data[-1]["dye_support"]
    assert len(tags["rows"]) == 4096 and [r[0] for r in tags["rows"]] == list(range(1, 4097))
    for row in tags["rows"]:
        assert sum(row[7:10]) == 336*3600
    for key, col in [("first_detected_exit", 1), ("first_detected_return", 2)]:
        assert final[key] == sum(r[col] is not None for r in tags["rows"])
    for key, col in [("detected_exit_crossings", 3), ("detected_return_crossings", 4), ("ever_supported_outside", 5), ("ever_unsupported", 6), ("sampled_inside_exposure_parcel_s", 7), ("sampled_outside_exposure_parcel_s", 8), ("unsupported_exposure_parcel_s", 9)]:
        assert final[key] == sum(r[col] for r in tags["rows"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prior", type=Path, required=True)
    p.add_argument("--audited", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--resource-wrapper", type=Path, required=True)
    args = p.parse_args()
    prior, audited, out = args.prior.resolve(), args.audited.resolve(), args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    began = time.monotonic()
    receipt = {"success": False, "started_utc": dt.datetime.now(dt.UTC).isoformat(), "cases": [], "fields": {},
               "plan_sha256": sha(HERE/"plan.json"), "diagnostic_plan_sha256": sha(HERE/"diagnostic-plan.json"),
               "origin_amendment_sha256": sha(HERE/"origin-amendment.json"), "release_origins_sha256": sha(HERE/"release-origins.json"),
               "runner_sha256": sha(__file__), "support_source_sha256": sha(HERE/"support.rs")}
    env = dict(os.environ, CARGO_HOME="/home/fdmr/.cargo", RUSTUP_HOME="/home/fdmr/.rustup", CARGO_BUILD_JOBS="1",
               RAYON_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    try:
        for filename in ("plan.json", "diagnostic-plan.json", "origin-amendment.json", "release-origins.json", "support.rs", "run_baseline.py"):
            shutil.copyfile(HERE/filename, out/filename)
        shutil.copyfile(args.resource_wrapper, out/"native_resource.py")
        for name in ("specs", "reference", "runs"):
            (out/name).mkdir()
        base_manifest = json.loads((audited/"source-manifest.json").read_text())
        assert tree(audited/"source") == base_manifest
        shutil.copyfile(audited/"source-manifest.json", out/"audited-source-manifest.json")
        source = out/"source"
        shutil.copytree(audited/"source", source)
        extend_harness(source/"tools/validation/tracer_flush/src/main.rs")
        manifest = tree(source)
        changes = {name for name in manifest if manifest[name] != base_manifest.get(name)}
        assert changes == {"tools/validation/tracer_flush/src/main.rs", "tools/validation/tracer_flush/src/support.rs"}
        write(out/"source-manifest.json", manifest)
        receipt["source_manifest_sha256"] = sha(out/"source-manifest.json")
        env["FDMR_RESEARCH_SOURCE_SHA256"] = receipt["source_manifest_sha256"]
        cargo = "/home/fdmr/.cargo/bin/cargo"
        common = ["--offline", "--locked", "--release", "--jobs", "1", "--manifest-path", str(source/"tools/validation/tracer_flush/Cargo.toml"), "--target-dir", str(out/"target")]
        for action in ("test", "build"):
            with (out/f"{action}.log").open("wb") as log:
                subprocess.run([cargo, action, *common], env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=600)
        binary = out/"target/release/tracer-flush-audit"
        identity = json.loads(subprocess.check_output([str(binary), "--identity"], env=env))
        assert identity == {"internal_max_dt_s": 60, "source_manifest_sha256": receipt["source_manifest_sha256"], "diagnostic_schema": 4}
        receipt["build"] = {"identity": identity, "binary_sha256": sha(binary)}
        cases = []
        for mode, seeds, folder in [("diffusive", (2027, 2028, 2029), "repair-dye"), ("advection", (2027,), "repair-isolation")]:
            original = json.loads((prior/(folder+"-specs")/"receipt.json").read_text())
            shutil.copyfile(prior/(folder+"-specs")/"receipt.json", out/"reference"/(folder+"-receipt.json"))
            if receipt["fields"]:
                assert receipt["fields"] == original["fields"]
            else:
                receipt["fields"] = original["fields"]
            for site in ("richmond_deep", "chipps"):
                for seed in seeds:
                    name = f"{site}-00-{mode}-{seed}-inner60-storage1-repair"
                    old = next(c for c in original["cases"] if c["name"] == name)
                    sp = prior/(folder+"-specs")/(name+".json")
                    assert sha(sp) == old["sha256"]
                    spec = json.loads(sp.read_text())
                    assert spec["start"] == 1795219200 and spec["end"] == 1796428800
                    assert spec["parcels"] == 4096 and spec["seed"] == seed and spec["storage"] is True
                    assert spec["track_gate"] is True and "integration_step_s" not in spec
                    proof = origin(spec)
                    shutil.copyfile(sp, out/"reference"/(name+".json"))
                    reference = prior/(folder+"-runs")/(name+".jsonl")
                    shutil.copyfile(reference, out/"reference"/(name+".jsonl"))
                    spec["support_initial_inside"] = True
                    write(out/"specs"/(name+".json"), spec)
                    paths = [path for n in spec["networks"] for key in ("channels", "nodes", "links") for path in n[key]]
                    paths += [path for m in spec["meshes"] for path in m["days"]]
                    assert set(paths) == set(receipt["fields"])
                    cases.append({"name": name, "site": site, "mode": mode, "seed": seed, "original_spec_sha256": old["sha256"],
                                  "spec_sha256": sha(out/"specs"/(name+".json")), "reference_sha256": sha(reference), "origin": proof})
        assert len(cases) == 8 and len(receipt["fields"]) == 105
        assert all(sha(path) == digest for path, digest in receipt["fields"].items())
        write(out/"preflight.json", {"cases": cases, "fields": receipt["fields"], "build": receipt["build"], "source_manifest_sha256": receipt["source_manifest_sha256"]})
        receipt["preflight_sha256"] = sha(out/"preflight.json")

        def run(case):
            name = case["name"]
            specpath, output = out/"specs"/(name+".json"), out/"runs"/(name+".jsonl")
            resource_path = out/"runs"/(name+"-resources.json")
            with (out/"runs"/(name+".log")).open("wb") as log:
                subprocess.run([sys.executable, str(out/"native_resource.py"), str(resource_path), str(binary), str(specpath), str(output)], env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=1210)
            data = rows(output)
            spec = json.loads(specpath.read_text())
            tags = json.loads(Path(str(output)+".support.json").read_text())
            audit(data, spec, tags)
            exact = original_rows(data) == rows(out/"reference"/(name+".jsonl"))
            assert exact, (name, "baseline changed after support diagnostics")
            return case | {"output_sha256": sha(output), "support_tags_sha256": sha(str(output)+".support.json"),
                           "legacy_parity": exact, "rows": len(data), "resources": json.loads(resource_path.read_text()),
                           "final_support": data[-1]["dye_support"]}

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            pending = [pool.submit(run, c) for c in cases]
            for future in concurrent.futures.as_completed(pending):
                result = future.result()
                receipt["cases"].append(result)
                write(out/"execution.json", receipt)
                print(json.dumps({"finished": result["name"], "legacy_parity": True}), flush=True)
        assert all(sha(path) == digest for path, digest in receipt["fields"].items())
        assert tree(source) == manifest
        receipt["success"] = True
    except BaseException as error:
        receipt["error"] = repr(error)
        raise
    finally:
        receipt["elapsed_s"] = time.monotonic()-began
        receipt["finished_utc"] = dt.datetime.now(dt.UTC).isoformat()
        write(out/"execution.json", receipt)


if __name__ == "__main__":
    main()
