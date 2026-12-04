"""Compact frozen contest reports without mixing units, versions or competitors.

Micro-average squared errors only within one region/reach/quantity/version/kind/
lead band/baseline provenance and comparison mask. This is descriptive coverage,
not an independent-events confidence interval or a universal model ranking.
"""

import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path


def summarize(directory):
    result = {"schema": 1, "interpretation": "Short prospective sample; historical simple baselines use revised observations. Repeated stations and issues are not independent events.", "regions": {}}
    for region in ("sf-bay-delta", "rhine-meuse", "columbia"):
        path = directory / f"{region}.json"
        data = json.loads(path.read_bytes())
        groups = [g for g in data["groups"] if g["classification"] == "prospective"]
        buckets = defaultdict(list)
        for group in groups:
            point = group["point"]
            for name, comparison in group["comparisons"].items():
                if comparison["status"] != "matched":
                    continue
                key = (point["reach"], point["quantity"], point["unit"], group["kind"],
                       json.dumps(group["model_version"], sort_keys=True), group["lead_band"],
                       group["baseline_provenance"], name)
                buckets[key].append((group, comparison))
        aggregates = []
        for key, rows in sorted(buckets.items(), key=lambda x: str(x[0])):
            reach, quantity, unit, kind, version, lead, baseline, comparison = key
            count = sum(c["support"]["pairs"] for _, c in rows)
            competitors = [name for name in rows[0][1] if isinstance(rows[0][1][name], dict) and "rmse" in rows[0][1][name]]
            metrics = {}
            for name in competitors:
                metrics[name] = {metric: sum(c["support"]["pairs"] * c[name][metric] ** (2 if metric == "rmse" else 1) for _, c in rows) / count
                                 for metric in ("rmse", "mae", "bias")}
                metrics[name]["rmse"] = math.sqrt(metrics[name]["rmse"])
            bounds = [c["support"]["elapsed_lead_hours"] for _, c in rows]
            aggregates.append({"reach": reach, "quantity": quantity, "unit": unit, "kind": kind,
                               "model_version": json.loads(version), "nominal_lead_band": lead,
                               "baseline_provenance": baseline, "comparison": comparison,
                               "pairs": count, "stations": sorted({g["point"]["site"] for g, _ in rows}),
                               "elapsed_lead_hours": [min(b[0] for b in bounds), max(b[1] for b in bounds)], "metrics": metrics})
        # Keep individual station/lead/version scores to expose regional regressions.
        compact_groups = [{k: v for k, v in g.items() if k != "leads"} for g in groups]
        result["regions"][region] = {"full_report_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                                     "generated": data["generated"], "horizon_readiness": data["horizon_readiness"],
                                     "exclusions": data["exclusions"], "prospective_exclusions": data["prospective_exclusions"],
                                     "aggregates": aggregates, "station_groups": compact_groups,
                                     "variant_comparisons": data["variant_comparisons"]}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(summarize(args.directory), separators=(",", ":"), allow_nan=False) + "\n", encoding="utf8")
