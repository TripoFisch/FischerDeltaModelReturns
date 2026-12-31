from pathlib import Path
import json

DAY = 86400
EXPECTED = {"rhine-meuse", "ny-harbor", "puget-sound", "columbia", "humboldt-bay",
            "mississippi-atchafalaya", "venice-lagoon", "bosporus"}


def check(result):
    assert set(result) == EXPECTED
    count = 0
    for name, r in result.items():
        assert r["route"] == "remote" and not r["reason"]
        assert 0 < r["seconds"] < r["budget"]
        assert 0 < r["request"] <= 24 * 2**20
        assert 0 < r["response"] <= r["maxResponse"] == 48 * 2**20
        if name == "bosporus":
            assert 3 < r["days"] <= 5
        else:
            assert r["days"] == 15
        assert {"flow_up", "flow_down", "level", "area", "depth"} <= set(r["fields"])
        for f in r["fields"].values():
            assert f["n"] > 0 and f["changed"] == f["max"] == 0
            count += f["n"]
        if "archive" in r:
            a = r["archive"]
            assert 0 < a["lastLead"] <= 14 * DAY
            assert a["sites"] > 0 and a["samples"] % a["sites"] == 0
            if name != "bosporus":
                assert a["samples"] == a["sites"] * 14 * 96
                assert a["lastLead"] > 14 * DAY - 900
        else:
            assert r["reader"]["columns"] > 0 and r["reader"]["end"] == r["targetEnd"]
    return count


if __name__ == "__main__":
    print(check(json.loads(Path(__file__).with_name("results.json").read_bytes())), "matched field values")
