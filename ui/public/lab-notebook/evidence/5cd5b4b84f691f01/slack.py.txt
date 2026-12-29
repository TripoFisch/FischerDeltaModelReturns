"""Common-interval field test of near-bed and upper velocity reversals."""

from observation import SITES, check, checked, finish, get, noaa
from observed import report, synthetic

if __name__ == "__main__":
    check("slack")
    files = get("support")
    for name, spec in files["sources"].items():
        if name.endswith(".json"):
            assert checked(name) == spec
    control = synthetic()
    rows = {}
    for name in SITES:
        t, a, b, meta = noaa(name)
        assert meta == files["noaa"][name]
        rows[name] = report(t, a[:, :-1], b[:, :-1])
    finish("slack", control=control, results=rows)
