"""Exercise the actual configured radar path at its full 384-hour cold start."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import time
import tomllib

import numpy as np

from fdmr_adapters import hfradar
from run import describe, sha, write


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    source, out = args.source.resolve(), args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out/"raw").mkdir()
    (out/"cache").mkdir()
    bay = tomllib.loads((source/"regions/sf-bay-delta/bay.toml").read_text())
    coast = tomllib.loads((source/"regions/sf-bay-delta/coast.toml").read_text())
    configs = {"coast": coast["currents_check"], "bay_offshore": bay["currents_checks"][0], "central_bay": bay["currents_check"]}
    write(out/"preparation.json", {"started_at": time.time(), "requested_hours": 384, "configs": configs,
                                   "adapter_sha256": sha(hfradar.__file__), "http_sha256": sha(hfradar.http.__file__),
                                   "runner_sha256": sha(__file__),
                                   "amendment_sha256": sha(source/"tools/validation/radar_provider_restore/operational-amendment.json")})
    requests = []
    original = hfradar.http.request

    def capture(url, **kwargs):
        rec = {"index": len(requests), "url": url, "started_at": time.time(), "options": kwargs}
        requests.append(rec)
        try:
            payload = original(url, **kwargs)
            path = out/"raw"/f"request-{rec['index']:03d}.nc.gz"
            path.write_bytes(gzip.compress(payload, mtime=0))
            rec.update({"success": True, "file": path.relative_to(out).as_posix(), "bytes": len(payload),
                        "sha256": hashlib.sha256(payload).hexdigest(), "compressed_sha256": sha(path)})
            return payload
        except Exception as error:
            rec.update({"success": False, "error": str(error)})
            raise
        finally:
            rec["elapsed_s"] = time.time()-rec["started_at"]
            write(out/"requests.json", requests)

    hfradar.http.request = capture
    results = {"requested_hours": 384, "cases": [], "scope": "Operational observation coverage, no model skill claim"}
    for name, config in configs.items():
        rec = {"name": name}
        cache = out/"cache"/(name+".npz")
        for phase in ("cold", "warm"):
            begin = time.time()
            first_request = len(requests)
            try:
                value = hfradar.fetch_configured(config, 384, cache)
                end_hour = int(begin//3600)*3600
                requested_start = end_hour-383*3600
                complete = value.t[0] <= requested_start and np.all(np.diff(value.t) == 3600)
                rec[phase] = {"success": True, "requested_start": requested_start, "requested_end": end_hour,
                              "historical_support_complete": bool(complete),
                              "terminal_missing_hours": max(0, int((end_hour-value.t[-1])/3600)),
                              "coverage": describe(value), "provenance": value.provenance,
                              "requests": list(range(first_request, len(requests))), "elapsed_s": time.time()-begin}
                if not complete:
                    raise ValueError("Configured path did not return the full requested history")
            except Exception as error:
                rec[phase] = {"success": False, "error": str(error), "requests": list(range(first_request, len(requests))),
                              "elapsed_s": time.time()-begin}
                break
        results["cases"].append(rec)
        write(out/"results.json", results)
    results["complete"] = True
    results["all_cold_and_warm_pass"] = all(c.get("cold", {}).get("success") and c.get("warm", {}).get("success") for c in results["cases"])
    results["cache_files"] = {p.name: {"sha256": sha(p), "bytes": p.stat().st_size} for p in sorted((out/"cache").iterdir()) if p.is_file()}
    write(out/"results.json", results)
    files = {p.relative_to(out).as_posix(): {"sha256": sha(p), "bytes": p.stat().st_size}
             for p in sorted(out.rglob("*")) if p.is_file() and p.suffix != ".npz"}
    if any(item["bytes"] > 8_000_000 for item in files.values()):
        raise ValueError("Public evidence item exceeds 8 MB")
    write(out/"manifest.json", {"files": files, "cache_policy": "Full uncompressed caches stay on compute, hash-bound; public raw chunks reproduce their observations."})
    print(json.dumps({"all_cold_and_warm_pass": results["all_cold_and_warm_pass"], "requests": len(requests)}), flush=True)


if __name__ == "__main__":
    main()
