"""Transfer reversal definitions to the independent 15-minute pressure-supported sites."""

from observation import check, checked, finish, get
from observed import report, synthetic
from usgs_read import MONTHS, archive

if __name__ == "__main__":
    check("independent")
    files = get("support")
    for name in ("observed.zip", "metadata.xml"):
        assert checked(name) == files["sources"][name]
    control = synthetic()
    rows = {}
    for name, a, windows in archive():
        site = {}
        for month in MONTHS:
            q = a[month]
            if month not in windows or min(q["valid_by_fortnight"]) < 0.8 * 1344:
                site[month] = {
                    "omitted": "insufficient fixed-bin support",
                    "wet": q["wet_rows"],
                    "n": q["total"],
                }
                continue
            t, along, cross, moving = windows[month]
            site[month] = report(t, along, cross, extra=moving)
        rows[name] = site
    finish("independent", control=control, results=rows)
