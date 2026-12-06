"""Bounded fixed-hour SFBOFS extraction with frozen coarse-cache parity; no scores."""

from pathlib import Path
from datetime import datetime, timezone
import argparse, gzip, hashlib, json, sys, time, urllib.request
import numpy as np


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write(p, v):
    Path(p).write_text(json.dumps(v, indent=2, allow_nan=False) + "\n")


def stamp(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y%m%dT%H%MZ")


def source_of(t):
    day = t // 86400 * 86400
    cycle = next(
        c
        for c in [day + h * 3600 for h in [3, 9, 15, 21]] + [day + 86400 + 3 * 3600]
        if c >= t
    )
    n = 6 - (cycle - t) // 3600
    d = datetime.fromtimestamp(cycle, timezone.utc)
    return f"https://noaa-nos-ofs-pds.s3.amazonaws.com/sfbofs/netcdf/{d:%Y/%m/%d}/sfbofs.t{d:%H}z.{d:%Y%m%d}.fields.n{n:03d}.nc"


def fetch(url, headers=None):
    for attempt in range(2):
        try:
            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "FischerDeltaModelReturns/1.2 research-source-audit",
                    **(headers or {}),
                },
            )
            with urllib.request.urlopen(request, timeout=45) as r:
                data = r.read(30000001)
                if len(data) > 30000000:
                    raise ValueError("Fixed maximum source-response bytes exceeded")
                return data, dict(r.headers), r.status
        except Exception:
            if attempt:
                raise
            time.sleep(2)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("study", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.mkdir(exist_ok=False)
    planpath = a.study / "source/native-hours-plan.json"
    plan = json.loads(planpath.read_text())
    template = a.study / "template.nc"
    assert (
        sha(template)
        == "135accdc4e8543882c4ebc2dd41f0081b66775dfaa12424178d079f4d146b89c"
    )
    sys.path.insert(0, str(a.study / "source/methods"))
    from fdmr_plugins.fvcom import fields, mesh
    from fdmr_plugins.fvcom.layout import read_layout

    layout = read_layout(template, fields.FLOW_VARS)
    lo, hi = layout.span(fields.FLOW_VARS)
    assert hi - lo <= 30000000
    coarsepath = Path(
        "/srv/fdmr-compute/research/whole-system-hour-20261204f/bay/input/bay/mesh.npz"
    )
    assert (
        sha(coarsepath)
        == "2b1a85e4d5fc3963268c90395bd6a7ae5a9e087c7134026bdaffa2b3ef4749ad"
    )
    coarse = mesh.Coarse.load(coarsepath)
    sigma = fields.sigma_interfaces(template)
    declared = {
        "plan_sha256": sha(planpath),
        "source_sha256": sha(__file__),
        "template_sha256": sha(template),
        "coarse_sha256": sha(coarsepath),
        "byte_range": [lo, hi],
        "layout": json.loads(layout.to_json()),
        "methods": {
            str(p.relative_to(a.study / "source/methods")): sha(p)
            for p in (a.study / "source/methods").rglob("*.py")
        },
    }
    write(a.output / "declaration.json", declared)
    result = {
        "complete": False,
        "all_coarse_parity_pass": False,
        "hours": [],
        "source_sha256": sha(__file__),
        "plan_sha256": sha(planpath),
    }
    (a.output / "raw").mkdir()
    (a.output / "native").mkdir()
    source_root = Path(
        "/srv/fdmr-compute/research/nearshore-join-20261204g/additional/bay"
    )
    for index in plan["hour_indices"]:
        t = 1795219200 + index * 3600
        url = source_of(t)
        row = {"hour_index": index, "valid_unix": t, "url": url, "success": False}
        try:
            data, headers, status = fetch(url, {"Range": f"bytes={lo}-{hi - 1}"})
            assert status == 206 and len(data) == hi - lo
            total = int(
                headers.get("Content-Range", headers.get("content-range", "")).split(
                    "/"
                )[-1]
            )
            assert total == layout.file_size
            rawfile = a.output / "raw" / (stamp(t) + ".bytes.gz")
            rawfile.write_bytes(gzip.compress(data, compresslevel=3))
            row.update(
                response_sha256=hashlib.sha256(data).hexdigest(),
                compressed_sha256=sha(rawfile),
                response_bytes=len(data),
                headers=headers,
            )
            when, reconstructed = fields.hour(
                layout, data, lo, coarse, False, None, (sigma, 2.0)
            )
            assert when == t
            cache = source_root / "hours" / (stamp(t) + ".npz")
            if not cache.exists():
                cache = source_root / "forecast" / (stamp(t) + ".npz")
            with np.load(cache) as z:
                parity = {
                    k: float(np.max(abs(reconstructed[k] - z[k])))
                    for k in ["u", "v", "level", "u_views", "v_views"]
                }
            row.update(
                coarse_cache_sha256=sha(cache),
                coarse_cache=str(cache),
                parity_max_abs=parity,
            )
            assert max(parity.values()) <= 1e-6, (
                "Source nowcast does not reproduce frozen cached hour"
            )
            ul = layout.decode("u", data, lo)[0]
            vl = layout.decode("v", data, lo)[0]
            zeta = layout.decode("zeta", data, lo)[0]
            h = fields.element_depth(coarse, zeta)
            np.savez_compressed(
                a.output / "native" / (stamp(t) + ".npz"),
                t=t,
                u_layers=ul,
                v_layers=vl,
                zeta=zeta,
                depth=h,
                sigma=sigma,
            )
            row.update(
                success=True,
                native_sha256=sha(a.output / "native" / (stamp(t) + ".npz")),
            )
        except Exception as e:
            row["error"] = repr(e)
        result["hours"].append(row)
        write(a.output / "progress.json", result)
        print(
            json.dumps(
                {
                    k: row[k]
                    for k in ["hour_index", "success", "error", "parity_max_abs"]
                    if k in row
                }
            ),
            flush=True,
        )
    result.update(
        complete=True, all_coarse_parity_pass=all(r["success"] for r in result["hours"])
    )
    write(a.output / "results.json", result)
    if not result["all_coarse_parity_pass"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
