"""Reproduce a scale comparison, not a New Hope operating schedule."""

from pathlib import Path
from datetime import date, datetime
from hashlib import sha256
import sys, json, logging, math
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "new_hope_outlet_20261230"
FT = 0.3048
ACRE = 43560 * FT**2
AF = ACRE * FT
CFS = FT**3
GPM = 231 * (FT / 12) ** 3 / 60
DAY = 86400


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(doc, page):
    return " ".join(PdfReader(doc).pages[page - 1].extract_text().split())


def verify_sources(folder):
    files = json.loads((HERE / "sources.json").read_bytes())
    checks = {
        "1986": {82: ["Thornton", "New Hope Tract", "railroad"]},
        "ndp": {21: ["Thornton", "New Hope"], 55: ["February 1986 Flooding"]},
        "display": {
            95: ["9,407 acres"],
            101: ["four pumping stations", "Beaver Slough"],
            102: ["Exhibit 6-3"],
        },
        "usbr": {
            46: [
                "July 12, 2004",
                "July 30, 2004",
                "780 cfs",
                "300 cfs",
                "Pump-out of the 140,000 acre-feet",
            ]
        },
        "dwr": {77: ["12,000 acres", "180 taf", "150,000 gallons", "350,000 gpm"]},
        "calfed": {134: ["July 12, 2004", "160,000 acre-feet", "December 18, 2004"]},
        "usgs": {
            7: ["less than 2 percent", "1,926 acre-ft"],
            10: ["Weekly", "03/01/95", "04/26/95"],
            11: ["1,926 763"],
        },
    }
    result = {}
    for name, criteria in checks.items():
        f = folder / (name + ".pdf")
        for page, phrases in criteria.items():
            s = read(f, page)
            for phrase in phrases:
                assert phrase.lower() in s.lower(), (name, page, phrase)
        result[name] = dict(sha256=digest(f), pages=sorted(criteria))
    tw = folder / "twitchell.html"
    assert b"3,636" in tw.read_bytes()
    result["twitchell"] = dict(sha256=digest(tw))
    # The indexed emergency plan returned 404 from the isolated guest.
    # Retain its second acreage for denominator sensitivity only.
    assert set(result) | {"ops"} == set(files)
    return result


def metrics(volume, days, area):
    assert min(volume, days, area) > 0
    q = volume / (days * DAY)
    return dict(
        m3=volume,
        days=days,
        m3_s=q,
        cfs=q / CFS,
        mm_day=1000 * volume / (days * area),
        area_km2=area / 1e6,
    )


def hope():
    prior = OUT / "results.json"
    assert (
        digest(prior)
        == "626b455e92a22ec4f2c21d7bdc386df7744a285c494fd585f291f6b6792aa99a"
    )
    study = json.loads(prior.read_bytes())
    area = study["inputs"]["active_m2"]
    answer = {}
    for rule, data in study["runs"].items():
        trials = []
        for row in data["folds"]:
            days = row["elapsed_s"] / DAY
            v = row["start_m3"] - row["finish_m3"]
            q = metrics(v, days, area)
            assert math.isclose(q["cfs"], row["mean_loss_cfs"], rel_tol=1e-8)
            assert math.isclose(q["m3_s"], row["mean_loss_m3_s"], rel_tol=1e-8)
            assert abs(days - 32) < 0.01
            q["same_volume_mm_per_day_if_whole_district"] = {
                str(a): metrics(v, days, a * ACRE)["mm_day"] for a in (9300, 9407)
            }
            trials.append(q)
        assert len(trials) == 2
        answer[rule] = trials
    return answer


def jones():
    span = (date(2004, 12, 18) - date(2004, 7, 12)).days
    weeks = (date(2004, 7, 30) - date(2004, 7, 12)).days
    area = 12000 * ACRE
    fleet = {str(n): n * GPM / CFS for n in (150000, 350000)}
    assert abs(fleet["350000"] - 780) < 1
    return dict(
        storage_estimates_af={"2004-06-30": 180000, "2004-07-12": 160000},
        mobilization_days=weeks,
        gpm_as_cfs=fleet,
        equivalent_pumped={
            str(d): metrics(140000 * AF, d, area) for d in (span - 1, span, span + 1)
        },
        constant_rate_scale={
            str(q): dict(
                mm_day=1000 * q * CFS * DAY / area,
                af_over_full_period=q * CFS * span * DAY / AF,
            )
            for q in (300, 780)
        },
    )


def twitchell(folder):
    # Weekly totals are differences from the *preceding* reading.
    report = folder / "usgs.pdf"
    s = read(report, 10).split("Date meter was read ")[1]
    dates, z = s.split(" East pump ")
    east, z = z.split(" West pump ")
    west, total = z.split(" Total ")
    days = [datetime.strptime(t, "%m/%d/%y").date() for t in dates.split()]
    a, b = days.index(date(1995, 3, 1)), days.index(date(1995, 4, 26))
    assert b - a == 8 and all(
        (days[i] - days[i - 1]).days == 7 for i in range(a + 1, b + 1)
    )
    series = []
    for array in [east, west, total]:
        assert len(array.split()) == len(days)
        series.append([float(u) for u in array.split()[a + 1 : b + 1]])
    for l, r, t in zip(*series):
        assert abs(l + r - t) < 0.011
    area = 3636 * ACRE
    windows = []
    for k in range(5):
        q = metrics(sum(series[2][k : k + 4]) * AF, 28, area)
        q["start"] = days[k + a].isoformat()
        q["end"] = days[k + a + 4].isoformat()
        q["meter_sensitivity_mm_day"] = [q["mm_day"] * f for f in (0.98, 1.02)]
        windows.append(q)
    m = read(report, 11)
    assert "1,300 756" in m and "626 7" in m and 1300 + 626 == 1926 and 756 + 7 == 763
    # Monthly observations can be one day either side of a nominal boundary.
    full = {str(n): metrics((1926 + 763) * AF, n, area) for n in [59, 61, 63]}
    return dict(weekly_28_days=windows, march_april_monthly=full)


def main(folder):
    if not __debug__:
        raise SystemExit("Assertions required")
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    sources = verify_sources(folder)
    result = dict(
        sources=sources,
        prior=digest(OUT / "results.json"),
        hope=hope(),
        twitchell=twitchell(folder),
        jones=jones(),
    )
    encoded = (
        json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
    path = HERE / "rates.json"
    if path.exists():
        assert path.read_bytes() == encoded
    else:
        with path.open("xb") as stream:
            stream.write(encoded)
    for k, rows in result["hope"].items():
        print(k, rows)
    print(result["jones"])
    print(result["twitchell"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
