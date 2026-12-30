"""Check the viewer geometry criteria. Invalid exterior areas are sensitivity only."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def inspect(folder):
    report = json.loads((folder / "pondpaint.json").read_bytes())
    source = json.loads((ROOT / "pondoutline.json").read_bytes())
    assert source["map"] == report["geometry"]
    assert source["pools"].keys() == report["pools"].keys()
    out = {}
    for name, row in report["pools"].items():
        assert source["pools"][name]["points"] == row["sample"]
        assert row["far_covered"] <= row["covered"] <= row["sample"]
        assert 0 <= row["far_covered"] <= row["far"] <= row["sample"]
        assert row["overlap_m2"] >= -1e-4 and row["holes_m2"] >= 0.0
        relative = row["union_m2"] / row["reference_m2"] - 1.0
        out[name] = {
            "relative": relative,
            "outside": row["sample"] - row["covered"],
            "far_outside": row["far"] - row["far_covered"],
            "passes": row["multi_valid"]
            and row["invalid"] == 0
            and abs(relative) <= 0.1
            and row["covered"] >= 0.99 * row["sample"],
        }
    return out


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    report = inspect(ROOT)
    assert report == json.loads((ROOT / "pondpaint-checks.json").read_bytes())
    print("viewer geometry", {k: v["passes"] for k, v in report.items()})
