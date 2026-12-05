"""Verify public radar evidence and replay the final configured adapter offline."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tarfile

import numpy as np


def sha(data):
    return hashlib.sha256(data).hexdigest()


def array_digest(a):
    return {"dtype": a.dtype.str, "shape": list(a.shape), "sha256": sha(np.ascontiguousarray(a).tobytes())}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("evidence", type=Path)
    ap.add_argument("--work", type=Path, required=True)
    args = ap.parse_args()
    evidence, work = args.evidence.resolve(), args.work.resolve()
    work.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((evidence/"manifest.json").read_text())
    for archive in manifest["archives"]:
        path = evidence/archive["file"]
        assert sha(path.read_bytes()) == archive["sha256"]
        with tarfile.open(path) as t:
            t.extractall(work, filter="data")
    for name, expected in manifest["files"].items():
        data = (work/name).read_bytes()
        assert len(data) == expected["bytes"] and sha(data) == expected["sha256"], name
    sys.path.insert(0, str(work/"source-final/python"))
    sys.path.insert(0, str(work/"source-final/tools/validation/radar_provider_restore"))
    from fdmr_adapters import hfradar
    from run import describe, parity

    initial = json.loads((work/"k1/results.json").read_text())
    initial_requests = json.loads((work/"k1/requests.json").read_text())
    def decoded(rec):
        request = initial_requests[rec["request"]]
        data = gzip.decompress((work/"k1"/request["file"]).read_bytes())
        assert sha(data) == request["sha256"]
        return hfradar.parse_nc(data, provider="ndbc_ncss")
    for rec in initial["historical"]:
        new = decoded(rec)
        assert describe(new) == rec["coverage"]
        with np.load(work/"k1"/(rec["name"]+"-frozen-subset.npz")) as z:
            old = hfradar.Currents(z["t"], z["lat"], z["lon"], z["u"], z["v"])
        assert parity(old, new) == rec["parity"]
    for rec in initial["fresh"]:
        new = decoded(rec)
        assert describe(new) == rec["coverage"]
        assert hfradar.freshness(new, 6, now=rec["freshness"]["checked_at"]) == rec["freshness"]
    assert len(initial["legacy"]) == 3 and all(not c["acquired"] for c in initial["legacy"])
    production = json.loads((work/"k2/results.json").read_text())
    preparation = json.loads((work/"k2/preparation.json").read_text())
    requests = json.loads((work/"k2/requests.json").read_text())
    expected_caches = json.loads((work/"normalized-cache-fields.json").read_text())
    cache_dir = work/"replayed-cache"
    cache_dir.mkdir()
    request_count = 0
    for case in production["cases"]:
        name = case["name"]
        for phase in ("cold", "warm"):
            rec = case[phase]
            pending = iter(rec["requests"])
            checked = []
            hfradar.time.time = lambda: requests[rec["requests"][0]]["started_at"]
            def offline(url, **kwargs):
                item = requests[next(pending)]
                assert url == item["url"] and item["success"]
                assert kwargs["max_bytes"] == item["options"]["max_bytes"]
                data = gzip.decompress((work/"k2"/item["file"]).read_bytes())
                assert sha(data) == item["sha256"]
                checked.append(item["index"])
                return data
            hfradar.http.request = offline
            value = hfradar.fetch_configured(preparation["configs"][name], 384, cache_dir/(name+".npz"))
            assert checked == rec["requests"]
            assert describe(value) == rec["coverage"]
            assert value.provenance["cached_hours_retained"] == rec["provenance"]["cached_hours_retained"]
            assert value.provenance["provider_history_merged"] is False
            request_count += len(checked)
    assert request_count == len(requests)
    for name, fields in expected_caches.items():
        with np.load(cache_dir/name) as z:
            assert sorted(z.files) == sorted(fields)
            for key in fields:
                assert array_digest(z[key]) == fields[key], (name, key)
    receipt = {"success": True, "manifest_sha256": sha((evidence/"manifest.json").read_bytes()),
               "payload_files_verified": len(manifest["files"]), "fixed_historical_cases": 2, "fixed_fresh_cases": 3,
               "preserved_failed_legacy_controls": 3, "cold_and_warm_phases": 6, "replayed_requests": request_count,
               "normalized_cache_fields_verified": sum(len(fields) for fields in expected_caches.values()),
               "final_adapter_sha256": sha(Path(hfradar.__file__).read_bytes()),
               "scope": "No network or original compute caches used. Public raw responses reproduced every reported overlap/coverage and full configured cold/warm cache arrays with the final source."}
    (args.work/"reproduction.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    main()
