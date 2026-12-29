"""Extract one regional weather series from archived forecast vintages."""

import sys
import os
import json
from pathlib import Path
from datetime import datetime, UTC
from concurrent.futures import ThreadPoolExecutor
import hashlib
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "longview_weather_20261227"))
import air_archive as archive

H = 3600
LEADS = [24 * d + h for d in range(15) for h in (6, 12, 18)]
STARTS = [
    int(datetime(y, 7, 1, 8, tzinfo=UTC).timestamp()) + 14 * 24 * H * j
    for j in range(11)
    for y in (2023, 2024, 2026)
]
EVENT = int(datetime(2024, 9, 26, 8, tzinfo=UTC).timestamp())
ROOT = Path(os.environ["RESEARCH"]) / "input/gefs-control"


def capture(origin, lead):
    # The existing collector expects a 03 UTC origin, 15 h after the
    # cycle. Shift that argument five hours earlier, independently verify
    # issue metadata and apply the true 08 UTC cutoff when decoding.
    return archive.record(ROOT, origin - 5 * H, lead)


def collect(pilot=False):
    with ThreadPoolExecutor(max_workers=5) as pool:
        for origin in [EVENT, *STARTS]:
            output = list(
                pool.map(
                    lambda lead: capture(origin, lead), LEADS[:1] if pilot else LEADS
                )
            )
            print(archive.date(origin), len(output), output[0], flush=True)
            if pilot:
                break


if __name__ == "__main__" and sys.argv[1] == "collect":
    collect(len(sys.argv) > 2)


def extract(data, issue, lead):
    import eccodes as ec

    h = ec.codes_new_from_message(data)

    def stamp(t):
        u = datetime.fromtimestamp(t, UTC)
        return int(u.strftime("%Y%m%d")), int(u.strftime("%H%M"))

    try:
        assert data[:4] == b"GRIB" and data[-4:] == b"7777"
        expected = dict(
            centre="kwbc",
            shortName="2t",
            units="K",
            level=2,
            typeOfLevel="heightAboveGround",
            forecastTime=lead,
            stepType="instant",
            perturbationNumber=0,
            gridType="regular_ll",
            Ni=720,
            Nj=361,
            iDirectionIncrementInDegrees=0.5,
            jDirectionIncrementInDegrees=0.5,
            latitudeOfFirstGridPointInDegrees=90.0,
            longitudeOfFirstGridPointInDegrees=0.0,
            iScansNegatively=0,
            jScansPositively=0,
            jPointsAreConsecutive=0,
            dataDate=stamp(issue)[0],
            dataTime=stamp(issue)[1],
            validityDate=stamp(issue + lead * H)[0],
            validityTime=stamp(issue + lead * H)[1],
        )
        for k, v in expected.items():
            assert ec.codes_get(h, k) == v, (k, v, ec.codes_get(h, k))
        # The four native grid centers around 38.05 N, 121.6 W.
        cells = ec.codes_get_elements(
            h, "values", [r * 720 + c for r in (104, 103) for c in (476, 477)]
        )
        cell = np.asarray(cells) - 273.15
        assert np.all((cell > -60) & (cell < 65))
        return float(cell @ np.array([0.18, 0.72, 0.02, 0.08]))
    finally:
        ec.codes_release(h)


def audit(origin, lead):
    issue = origin - 20 * H
    folder = archive.location(ROOT, origin - 5 * H, lead)
    receipt = folder / "receipt.json"
    if not receipt.is_file():
        return dict(status="missing")
    rec = json.loads(receipt.read_text())
    assert rec["url"] == archive.source_url(issue, "c00", lead) and rec["lead"] == lead
    index = (folder / "index.idx").read_bytes()
    message = (folder / "temperature.grib2").read_bytes()
    start, stop = archive.bounds(index, issue, lead)
    assert list((start, stop)) == rec["range"] and len(message) == stop - start
    for key, content in (("index", index), ("field", message)):
        assert hashlib.sha256(content).hexdigest() == rec[key]["sha256"]
    if max(rec["index"]["modified"], rec["field"]["modified"]) > origin:
        return dict(**rec, status="late")
    assert min(rec["index"]["modified"], rec["field"]["modified"]) >= issue
    return dict(**rec, status="supported", air=extract(message, issue, lead))


def archive_tables():
    cases = {}
    for t in [EVENT, *STARTS]:
        checks = {str(h): audit(t, h) for h in LEADS}
        n = sum(r["status"] == "supported" for r in checks.values())
        print(archive.date(t), n, len(checks))
        cases[archive.date(t)] = dict(
            start=t, source_issue=t - 20 * H, complete=n == len(LEADS), checks=checks
        )
    (HERE / "air-vintages.json").write_text(
        json.dumps(cases, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__" and sys.argv[1] == "audit":
    archive_tables()
