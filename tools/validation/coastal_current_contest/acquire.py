"""One bounded production-path cold-cache request; retain provider failures."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from fdmr_adapters import hfradar


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def describe(value):
    finite = np.isfinite(value.u) & np.isfinite(value.v)
    after = value.t >= datetime(2026, 12, 5, tzinfo=UTC).timestamp()
    return {
        "times": [float(value.t[0]), float(value.t[-1])], "shape": list(finite.shape),
        "finite_pairs": int(finite.sum()), "hours_with_vectors": int(finite.any(axis=(1, 2)).sum()),
        "after_frozen_model_window": {"clock_hours": int(after.sum()),
                                      "hours_with_vectors": int(finite[after].any(axis=(1, 2)).sum()),
                                      "finite_pairs": int(finite[after].sum())},
        "quality": {key: {"finite": int(np.isfinite(a).sum()),
                          "quantiles": np.quantile(a[np.isfinite(a)], [0, .5, 1]).tolist() if np.isfinite(a).any() else None}
                    for key, a in (value.quality or {}).items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out/"raw").mkdir()
    (args.out/"cache").mkdir()
    plan = json.loads(args.plan.read_text())
    config = {key: plan["acquisition"][key] for key in ["provider", "server", "dataset", "box", "maximum_age_hours"]}
    config["max_age_hours"] = config.pop("maximum_age_hours")
    config["fallbacks"] = [plan["acquisition"]["fallback"]]
    preparation = {"plan_sha256": sha(args.plan), "source_sha256": sha(__file__),
                   "adapter_sha256": sha(hfradar.__file__), "http_sha256": sha(hfradar.http.__file__),
                   "started_at": time.time(), "config": config, "requested_hours": plan["acquisition"]["hours"]}
    write(args.out/"preparation.json", preparation)
    records = []
    original = hfradar.http.request

    def capture(url, **kwargs):
        record = {"index": len(records), "url": url, "request_options": kwargs, "started_at": time.time()}
        records.append(record)
        try:
            payload = original(url, **kwargs)
            path = args.out/"raw"/f"request-{record['index']:02d}.nc.gz"
            path.write_bytes(gzip.compress(payload, mtime=0))
            record.update(success=True, file=path.relative_to(args.out).as_posix(), bytes=len(payload),
                          sha256=hashlib.sha256(payload).hexdigest(), compressed_sha256=sha(path))
            return payload
        except Exception as error:
            record.update(success=False, error=str(error))
            raise
        finally:
            record["elapsed_s"] = time.time()-record["started_at"]
            write(args.out/"requests.json", records)

    hfradar.http.request = capture
    result = {"plan_sha256": preparation["plan_sha256"], "provider_histories_merged": False}
    try:
        value = hfradar.fetch_configured(config, preparation["requested_hours"], args.out/"cache"/"coast.npz")
        np.savez_compressed(args.out/"normalized.npz", t=value.t, lat=value.lat, lon=value.lon,
                            u=value.u, v=value.v, **{"qc_"+key: a for key, a in (value.quality or {}).items()})
        result.update(success=True, coverage=describe(value), freshness=hfradar.freshness(value, 6), provenance=value.provenance,
                      normalized_sha256=sha(args.out/"normalized.npz"))
    except (OSError, ValueError, RuntimeError) as error:
        result.update(success=False, error=str(error))
    result.update(elapsed_s=time.time()-preparation["started_at"], completed_at=time.time())
    write(args.out/"results.json", result)
    print(json.dumps(result), flush=True)
    if not result["success"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
