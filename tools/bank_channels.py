"""Each Delta channel's bank type from the region's shoreline survey (#139).

    python tools/bank_channels.py REGION_DIR GRID_PREFIX

GRID_PREFIX: DWR's DSM2 grid shapefiles' common prefix (dsm2.toml `grid`,
e.g. .../shapefiles/i12_DSM2_Grid_V2020-04-16_Hist_), from DWR's grid release
(ref:dwr2026dsm2grid). Reads REGION_DIR/banks.toml [esi] and [channels]
(`near_m`, `step_m`), REGION_DIR/shoreline_esi.json (tools/esi_shoreline.py)
and substances/banks.toml (each bank type's ESI classes), and writes
REGION_DIR/bank_channels.json: each channel the survey types, by DWR's channel
number, with its bank type and how many of its samples each type covered
(fdmr_plugins.banks.channel_banks). The Delta's publish gives each typed
channel its `bank` in the network geometry (docs/format.md).

An off-cycle tool: run again when the survey, the grid or the bank types change.
"""

from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python"))

from fdmr_plugins.banks import channel_banks  # noqa: E402
from fdmr_plugins.dsm2.grid import utm_to_lonlat  # noqa: E402


def centrelines(prefix: str, zone: int = 10) -> dict[int, list[tuple[float, float]]]:
    import shapefile  # pyshp

    with shapefile.Reader(f"{prefix}channels_centerlines") as r:
        return {int(sr.record[0]): [utm_to_lonlat(x, y, zone) for x, y in sr.shape.points] for sr in r.iterShapeRecords()}


def main(argv: list[str]) -> int:
    region, prefix = Path(argv[0]), argv[1]
    cfg = tomllib.loads((region / "banks.toml").read_text(encoding="utf-8"))
    esi, ch = cfg["esi"], cfg.get("channels", {})
    survey = json.loads((region / "shoreline_esi.json").read_text(encoding="utf-8"))
    to_bank = {c: b["id"] for b in tomllib.loads((ROOT / "substances" / "banks.toml").read_text(encoding="utf-8"))["bank"]
               for c in b.get("esi", [])}
    w, s, e, n = esi["box"]
    lines = centrelines(prefix)
    inside = {c: ln for c, ln in lines.items() if any(w <= x <= e and s <= y <= n for x, y in ln)}
    got = channel_banks(inside, survey["lines"], to_bank, float(ch.get("near_m", esi.get("near_m", 300.0))),
                        float(ch.get("step_m", 50.0)))
    typed = {str(c): v for c, v in sorted(got.items()) if v["type"]}
    out = {"source": "tools/bank_channels.py", "survey": survey["ref"], "grid": Path(prefix).name,
           "near_m": float(ch.get("near_m", esi.get("near_m", 300.0))), "step_m": float(ch.get("step_m", 50.0)),
           "channels_in_box": len(inside), "channels": typed}
    (region / "bank_channels.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    by: dict[str, int] = {}
    for v in typed.values():
        by[v["type"]] = by.get(v["type"], 0) + 1
    print(f"{len(typed)} of {len(inside)} channels in the survey's box typed: {dict(sorted(by.items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
