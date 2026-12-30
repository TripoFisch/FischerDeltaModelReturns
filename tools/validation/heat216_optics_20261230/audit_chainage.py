"""Check geometric registration arithmetic without distributing the original grid."""

import hashlib
import json
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REGION = HERE.parents[2] / "regions/sf-bay-delta"


def checks(z):
    receipt = HERE.parent / "delta_turner_maps_20261230/map.json"
    assert z["archive"] == json.loads(receipt.read_bytes())["archive_sha256"]
    for key, file in (
        ("turner", receipt),
        ("settings", REGION / "dsm2.toml"),
        ("anchors", REGION / "overlays.toml"),
    ):
        assert z[key] == hashlib.sha256(file.read_bytes()).hexdigest()
    cfg = tomllib.loads((REGION / "dsm2.toml").read_text())
    sites = {
        "temperature": cfg["temp_checks"],
        "sediment": cfg["sediment_checks"],
        "ec": cfg["assimilation"]["stations"],
    }
    table = {}
    assert set(z["sites"]) == {r["site"] for r in sites["temperature"]}
    for site, row in z["sites"].items():
        lengths = row["distances_ft"]
        for name, station in sites.items():
            r = [x for x in station if x["site"] == site]
            if not r:
                assert name not in lengths
                continue
            assert (
                len(r) == 1
                and lengths[name] == r[0]["distance"]
                and row["channel"] == r[0]["channel"]
            )
        notes = {
            "hydraulic_delta_m": (lengths["temperature"] - lengths["ec"]) * 0.3048,
            "anchor": "anchor" in row,
        }
        for key, metric in (("absolute", "axis_m"), ("scaled", "hydraulic_m")):
            item = row[key]
            assert item["unsupported"] == [
                k for k, v in lengths.items() if not 0 <= v * 0.3048 <= row[metric]
            ]
            notes[key + "_flag"] = (
                item["separation_m"] is not None and item["separation_m"] > 100.0
            )
        if "anchor" in row:
            point = row["anchor"]
            assert (
                abs(
                    row["hydraulic_m"] * point["projected_fraction"] / 0.3048
                    - point["projected_ft"]
                )
                < 1.0e-7
            )
            assert point["nearest_gap_m"] <= point["axis_gap_m"]
            inc = []
            for field in ("absolute", "scaled"):
                g = row[field]["offsets_m"]
                assert all(
                    point["axis_gap_m"] <= value + 1.0e-8 for value in g.values()
                )
                inc.append(g["temperature"] - g["ec"])
            notes["nearer"] = (
                "ec"
                if min(inc) >= 100
                else "temperature"
                if max(inc) <= -100
                else "unresolved"
            )
        table[site] = notes
    return table


if __name__ == "__main__":
    x = checks(json.loads((HERE / "chainage.json").read_bytes()))
    assert x == json.loads((HERE / "chainage-checks.json").read_bytes())
    print(x)
