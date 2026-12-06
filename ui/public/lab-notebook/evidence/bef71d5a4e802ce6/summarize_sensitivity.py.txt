"""Compact, loss-explicit view of every post-run sensitivity comparison."""
import argparse
import hashlib
import json
from pathlib import Path


def summarize(path):
    report = json.loads(path.read_text())
    output = {"classification": "Post-run numerical sensitivity; no exact or observed reference",
              "source_sha256": report["source_sha256"], "report_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "comparisons": [], "errors": report["errors"]}
    for row in report["comparisons"]:
        result = {key: row[key] for key in ("scheme", "kind", "coarse", "fine", "same_cell_layer_layout", "owner_final_fine_minus_coarse")}
        result["common_times"] = len(row["common_times_s"])
        for old, new in (("owner_differences", "owner_difference"), ("raw_field_differences", "raw_field_difference")):
            result[new] = {q: {k: v[k] for k in ("rms", "max_abs")} for q, v in row[old].items()}
        result["cumulative_port_difference"] = {k: row["cumulative_port_difference"][k] for k in ("rms", "max_abs")}
        output["comparisons"].append(result)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x") as stream:
        json.dump(summarize(args.report), stream, indent=2, allow_nan=False)
        stream.write("\n")
