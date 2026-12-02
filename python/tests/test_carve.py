"""Part of a block (#178): its own values, carving it out as a block of its
own with the interfaces made where it is cut, the contract checker's view of
both, and the what-if edits that make them (fdmr_plugins.carve,
fdmr_runner.whatif, tools/check_contract.py)."""

import importlib.util
import shutil
import sys
import tomllib
from pathlib import Path

import pytest

from fdmr_plugins import carve
from fdmr_plugins.dsm2 import study
from fdmr_runner import whatif

ROOT = Path(__file__).resolve().parents[2]


def checker(whatif_copy=True):
    spec = importlib.util.spec_from_file_location("check_contract_178", ROOT / "tools" / "check_contract.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod.Checker(ROOT, whatif=whatif_copy)


@pytest.fixture
def rm(tmp_path):
    """A copy of the Rhine-Meuse region, to carve in."""
    shutil.copytree(ROOT / "regions" / "rhine-meuse", tmp_path / "rhine-meuse")
    return tmp_path / "rhine-meuse"


def problems(region):
    ch = checker()
    ch.region(region)
    return ch.problems


@pytest.mark.parametrize("raw, says", [
    ({"channels": []}, "1 to 500"),
    ({"channels": ["a b"]}, "letters, digits"),
    ({"stretch": {"from_m": 5000, "to_m": 1000}}, "to_m past from_m"),
    ({"channels": ["a"], "stretch": {"from_m": 0, "to_m": 1}}, "either channels or a stretch"),
    ([1, 2], "parts must be"),
])
def test_a_bad_selection_says_what_is_wrong(raw, says):
    assert says in carve.selection(raw)


def test_a_selection_reads_back_as_written():
    s = carve.selection({"channels": ["lek", 121, "lek"]})
    assert s.channels == ("lek", "121") and s.as_dict() == {"channels": ["lek", "121"]} and s.text() == "channels lek, 121"
    r = carve.selection({"stretch": {"from_m": 20_000, "to_m": 45_000}})
    assert r.stretch == (20_000.0, 45_000.0) and r.text() == "20-45 km"


def test_a_part_meets_the_rest_of_its_block_where_it_shares_a_junction(rm):
    topo = carve.topology(rm, "tidal")
    assert topo.channels["lek"] == ("hagestein", "kinderdijk")
    assert carve.cuts(topo, carve.Selection(channels=("lek",))) == ["kinderdijk"]
    # The Lek and the Noord together: cut where the Nieuwe Maas meets them, and at Dordrecht.
    assert carve.cuts(topo, carve.Selection(channels=("lek", "noord"))) == ["kinderdijk", "dordrecht"]
    # A river's stretch: at its two ends, but not at the reach's own top.
    assert carve.cuts(None, carve.Selection(stretch=(0.0, 30_000.0))) == ["30000"]
    assert carve.cuts(carve.Topology({}, {}, 40_000.0, True), carve.Selection(stretch=(10_000.0, 40_000.0))) == ["10000"]


def test_a_carved_network_part_is_a_block_its_parent_and_the_checker_agree_on(rm):
    made = carve.write_carve(rm, "tidal", "lek-reach", carve.Selection(channels=("lek",)), {"manning": 0.03}, "ref:rws_ddapi",
                             name="The Lek")
    assert made.cuts == ["kinderdijk"]
    d = tomllib.loads((rm / "blocks" / "lek-reach.toml").read_text(encoding="utf-8"))["block"]
    parent = tomllib.loads((rm / "blocks" / "tidal.toml").read_text(encoding="utf-8"))["block"]
    assert d["carved_from"] == "tidal" and d["reach"] == "tidal" and d["parts"] == {"channels": ["lek"]}
    assert d["laws"] == parent["laws"] and d["values"]["manning"]["value"] == 0.03
    (cut,) = d["port"]
    assert cut == {"id": "kinderdijk", "kind": "cut", "joins": "tidal:cut:lek-reach@kinderdijk", "role": "shares",
                   "where": [4.619, 51.889], "layers": {"scheme": "single"},
                   "quantities": ["discharge", "level", "salinity", "parcels"], "note": cut["note"]}
    back = [p for p in parent["port"] if p.get("kind") == "cut" and p["joins"].startswith("lek-reach:")]
    assert [p["id"] for p in back] == ["lek-reach@kinderdijk"] and back[0]["joins"] == "lek-reach:cut:kinderdijk"
    assert problems(rm) == []
    # The rest of the parent is unchanged: only the cut's port added.
    old = (ROOT / "regions" / "rhine-meuse" / "blocks" / "tidal.toml").read_text(encoding="utf-8")
    assert (rm / "blocks" / "tidal.toml").read_text(encoding="utf-8").startswith(old.rstrip("\n"))
    # The runner reads the carved block's values for its channels.
    assert carve.channel_values(rm, "tidal") == {"lek": {"manning": 0.03}}


@pytest.mark.parametrize("sel, values, says", [
    (("lek",), {"manning": 0.5}, "manning must be a number from 0.005 to 0.2"),
    (("nowhere",), {}, "no channel nowhere"),
    (("lek",), {"chezy": 50}, "not a part's value"),
])
def test_a_carve_that_cannot_be_made_writes_nothing(rm, sel, values, says):
    before = (rm / "blocks" / "tidal.toml").read_text(encoding="utf-8")
    with pytest.raises(ValueError, match=says):
        carve.write_carve(rm, "tidal", "x", carve.Selection(channels=sel), values, "ref:rws_ddapi")
    assert not (rm / "blocks" / "x.toml").exists() and (rm / "blocks" / "tidal.toml").read_text(encoding="utf-8") == before


def test_blocks_do_not_overlap_and_a_carved_block_is_not_carved_again(rm):
    carve.write_carve(rm, "tidal", "lek-reach", carve.Selection(channels=("lek",)), {}, "ref:rws_ddapi")
    with pytest.raises(ValueError, match="overlaps lek-reach"):
        carve.write_carve(rm, "tidal", "two", carve.Selection(channels=("lek", "noord")), {}, "ref:rws_ddapi")
    with pytest.raises(ValueError, match="carved itself"):
        carve.write_carve(rm, "lek-reach", "three", carve.Selection(channels=("lek",)), {}, "ref:rws_ddapi")
    whole = tomllib.loads((rm / "tidal.toml").read_text(encoding="utf-8"))
    with pytest.raises(ValueError, match="whole block"):
        carve.carve(tomllib.loads((rm / "blocks" / "tidal.toml").read_text(encoding="utf-8")), "all", carve.Selection(
            channels=tuple(c["id"] for c in whole["channels"])), {}, "ref:rws_ddapi", carve.topology(rm, "tidal"))


def test_the_checker_refuses_a_carve_its_parent_does_not_match(rm):
    carve.write_carve(rm, "tidal", "lek-reach", carve.Selection(channels=("lek",)), {}, "ref:rws_ddapi")
    f = rm / "blocks" / "lek-reach.toml"
    text = f.read_text(encoding="utf-8")
    f.write_text(text.replace('flow = "saint-venant-preissmann"', 'flow = "dsm2-hydro"'), encoding="utf-8")
    assert any("no solver of ours takes a law of its own" in p for p in problems(rm))
    f.write_text(text.replace('channels = ["lek"]', 'channels = ["lek", "noord"]'), encoding="utf-8")
    assert any("the part meets the rest of tidal at ['dordrecht', 'kinderdijk']" in p for p in problems(rm))
    f.write_text(text.replace('role = "shares"', 'role = "takes-level"'), encoding="utf-8")
    assert any("both sides of a cut solve together" in p for p in problems(rm))
    f.write_text(text, encoding="utf-8")
    (rm / "parts.toml").write_text('[[part]]\nblock = "tidal"\nchannels = ["nowhere"]\nmanning = { value = 0.03, source = "ref:rws_ddapi" }\n',
                                   encoding="utf-8")
    assert any("parts.toml" in p and "no channel nowhere" in p for p in problems(rm))


def test_a_rivers_stretch_is_carved_at_its_two_ends(rm):
    made = carve.write_carve(rm, "waal", "waal-bends", carve.Selection(stretch=(30_000.0, 50_000.0)), {"dispersion_factor": 2.0},
                             "ref:rws_ddapi")
    assert made.cuts == ["30000", "50000"]
    d = tomllib.loads((rm / "blocks" / "waal-bends.toml").read_text(encoding="utf-8"))["block"]
    assert [p["joins"] for p in d["port"]] == ["waal:cut:waal-bends@30000", "waal:cut:waal-bends@50000"]
    assert d["port"][0]["quantities"] == ["discharge", "parcels"]
    assert problems(rm) == []
    with pytest.raises(ValueError, match="takes no manning"):
        carve.write_carve(rm, "waal", "x", carve.Selection(stretch=(0.0, 1000.0)), {"manning": 0.03}, "ref:rws_ddapi")
    # The routing takes the factor on the elements whose middles are in the stretch.
    assert carve.stretch_factors(rm, "waal") == [(30_000.0, 50_000.0, 2.0)]
    assert carve.element_factors([(25_000, 35_000), (35_000, 45_000), (49_000, 52_000)], [(30_000.0, 50_000.0, 2.0)]) == [2.0, 2.0, 1.0]


def test_parts_values_set_and_multiply_in_order(rm):
    carve.add_part(rm, "tidal", carve.Selection(channels=("noord", "lek")), {"manning": 0.03, "dispersion_factor": 2.0}, "ref:rws_ddapi")
    carve.add_part(rm, "tidal", carve.Selection(channels=("lek",)), {"manning": 0.02, "dispersion_factor": 1.5}, "ref:rws_ddapi")
    assert carve.channel_values(rm, "tidal") == {"noord": {"manning": 0.03, "dispersion_factor": 2.0},
                                                 "lek": {"manning": 0.02, "dispersion_factor": 3.0}}
    assert problems(rm) == []


def test_dwrs_channel_table_takes_a_parts_values():
    grid = "\n".join(["CHANNEL", "CHAN_NO  LENGTH  MANNING  DISPERSION  UPNODE  DOWNNODE",
                      "54   10000  0.035  1500  52  53", "121  5000  0.022  1200  110  111", "END", ""])
    text, changed = study.with_channel_values(grid, {"121": {"manning": 0.03, "dispersion_factor": 2.0}})
    assert "121  5000  0.03  2400  110  111" in text and "54   10000  0.035  1500" in text
    assert changed == [{"channel": "121", "was": {"manning": "0.022", "dispersion": "1200"},
                        "now": {"manning": "0.03", "dispersion": "2400"}}]


def test_part_and_carve_edits_are_made_in_the_copy_and_refused_with_reasons(rm):
    edits = [
        {"change": "carve", "block": "tidal", "id": "lek-reach", "parts": {"channels": ["lek"]}, "values": {"manning": 0.03},
         "title": "The Lek"},
        {"change": "part", "block": "tidal", "parts": {"channels": ["noord"]}, "name": "manning", "to": 0.022},
        {"change": "part", "block": "waal", "parts": {"stretch": {"from_m": 20_000, "to_m": 40_000}}, "name": "dispersion_factor", "to": 3},
        {"change": "carve", "block": "tidal", "id": "again", "parts": {"channels": ["lek"]}, "values": {}},
        {"change": "carve", "block": "tidal", "id": "own-law", "parts": {"channels": ["noord"]}, "values": {},
         "laws": {"flow": "dsm2-hydro"}},
        {"change": "part", "block": "waal", "parts": {"channels": ["x"]}, "name": "dispersion_factor", "to": 2},
    ]
    spec = {"format": "fdmr-model-edit", "version": [0, 1], "region": "rhine-meuse", "edits": edits}
    assert whatif.check(spec, {"rhine-meuse"}) == []
    out, touched = whatif.part_edits(rm, edits, None, ROOT)
    assert [o["made"] for o in out] == [True, True, True, False, False, False]
    assert out[0]["cuts"] == ["kinderdijk"] and "shares" in out[0]["how"]
    assert "overlaps lek-reach" in out[3]["why"] and "none of ours does yet" in out[4]["why"]
    assert "a stretch" in out[5]["why"]
    assert touched == {"tidal", "waal"}
    assert carve.channel_values(rm, "tidal") == {"lek": {"manning": 0.03}, "noord": {"manning": 0.022}}
    (b,) = whatif.carved_blocks(rm, {"lek-reach"})
    assert b["carved_from"] == "tidal" and b["name"] == "The Lek" and b["ports"][0]["joins"] == "tidal:cut:lek-reach@kinderdijk"


@pytest.mark.parametrize("edit, says", [
    ({"change": "part", "block": "tidal", "parts": {"channels": ["lek"]}, "name": "manning", "to": 2}, "manning must be"),
    ({"change": "carve", "block": "tidal", "id": "Lek!", "parts": {"channels": ["lek"]}}, "new block's id"),
    ({"change": "carve", "block": "tidal", "id": "lek", "parts": {}}, "either channels or a stretch"),
])
def test_a_bad_part_edit_is_refused_by_the_endpoint(edit, says):
    spec = {"format": "fdmr-model-edit", "version": [0, 1], "region": "rhine-meuse", "edits": [edit]}
    assert any(says in p for p in whatif.check(spec, {"rhine-meuse"}))
