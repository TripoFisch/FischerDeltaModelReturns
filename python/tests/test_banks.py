"""A network channel's bank type from a shoreline survey (#139)."""

import json
import tomllib
from pathlib import Path

from fdmr_plugins.banks import channel_banks
from fdmr_plugins.dsm2.grid import Channel
from fdmr_runner.delta import with_banks

ROOT = Path(__file__).resolve().parents[2]
M = 1 / 111_320.0  # degrees per metre near the equator


def test_a_channel_takes_the_bank_type_along_most_of_it():
    # A channel 1 km east along the equator; marsh 100 m north of it along
    # 700 m, riprap 100 m south along 300 m, and a seawall 1 km off.
    ch = {7: [(0.0, 0.0), (1000 * M, 0.0)], 8: [(0.0, 0.05), (1000 * M, 0.05)]}
    lines = [
        {"esi": "10A", "line": [[0.0, 100 * M], [700 * M, 100 * M]]},
        {"esi": "6B", "line": [[700 * M, -100 * M], [1000 * M, -100 * M]]},
        {"esi": "1A", "line": [[0.0, 1000 * M], [1000 * M, 1000 * M]]},
    ]
    to_bank = {"10A": "marsh-edge", "6B": "riprap-levee"}
    got = channel_banks(ch, lines, to_bank, near_m=300.0)
    assert got[7]["type"] == "marsh-edge"
    assert got[7]["by_type"]["marsh-edge"] > got[7]["by_type"]["riprap-levee"] > 0
    # No shoreline near: untyped, never a default.
    assert got[8]["type"] is None and got[8]["by_type"] == {}
    # Typed over less than half its length: untyped. Riprap within 120 m of
    # the channel's last 366 m only (100 m off, from 634 m along).
    half = channel_banks({9: [(0.0, 0.0), (1000 * M, 0.0)]}, lines[1:2], to_bank, near_m=120.0)
    assert half[9]["type"] is None


def test_the_delta_publishes_bank_types_and_the_types_have_their_n(tmp_path):
    (tmp_path / "bank_channels.json").write_text(json.dumps({"channels": {"2": {"type": "marsh-edge"}}}))
    chans = [Channel(1, 1, 2, 10.0, []), Channel(2, 2, 3, 10.0, [])]
    out = with_banks([{"manning": 0.03}, {"manning": 0.025}], chans, tmp_path)
    assert out == [{"manning": 0.03}, {"manning": 0.025, "bank": "marsh-edge"}]
    assert with_banks([{"manning": 0.03}], chans[:1], tmp_path / "none") == [{"manning": 0.03}]
    # Every bank type has a sourced Manning's n within its range, and the
    # region's typed channels name bank types that exist.
    banks = tomllib.loads((ROOT / "substances" / "banks.toml").read_text(encoding="utf-8"))["bank"]
    for b in banks:
        n = b["manning"]
        assert n["source"].startswith("ref:") and n["range"][0] <= n["value"] <= n["range"][1]
    ids = {b["id"] for b in banks}
    typed = json.loads((ROOT / "regions" / "sf-bay-delta" / "bank_channels.json").read_text(encoding="utf-8"))["channels"]
    assert typed and all(v["type"] in ids for v in typed.values())
