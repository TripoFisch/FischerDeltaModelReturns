"""Do not treat nearby Sacramento gauges as an alternative for Gridley."""

import csv
import io
from zipfile import ZipFile

from fdmr_adapters import cnrfc

from gridley_sources import DATES, NOAA, H, fetch, issue, save, time0


def probe(start):
    tag = issue(start)
    url = NOAA + tag + "_LowerSacramento_csv_export.zip"
    path, receipt = fetch("group-cnrfc-" + tag, url)
    info = {**receipt, "hourly_gridley": 0}
    if receipt["status"] != 200:
        return info
    published = receipt["modified"]
    launch = time0(start)
    info["available"] = bool(published and launch - 20 * H < published <= launch)
    with ZipFile(path) as pack:
        [name] = pack.namelist()
        assert name.startswith(tag + "_LowerSacramento_")
        with io.TextIOWrapper(pack.open(name), encoding="utf-8-sig") as f:
            stream = csv.reader(f)
            header, units = next(stream), next(stream)
            info["names"] = sorted(set(header[1:]))
            info["types"] = [units[i] for i, v in enumerate(header) if v == "GRIC1"]
    if info["available"] and "QINE" in info["types"]:
        origin, raw = cnrfc.parse(path.read_bytes(), ["GRIC1"])
        assert origin == tag
        allowed = {launch + i * H for i in range(1, 337)}
        info["hourly_gridley"] = sum(
            x.t in allowed and x.value >= 0 for x in raw["GRIC1"]
        )
    return info


if __name__ == "__main__":
    output = {d: probe(d) for d in DATES["2023"]}
    save("alternate", output)
    for d, x in output.items():
        print(d, x["status"], x.get("available"), x.get("types"), x["hourly_gridley"])
