"""Recover the identity of the small NCEI metadata checks if needed."""

from archive_shelf import DAYS
from ofs_station import catalog
from ofs_subset import DAP, request


def main():
    day = DAYS[0]
    path = catalog(day)
    if not path:
        return
    url = DAP + path
    for extension in ["dds", "das"]:
        request("tds-" + day + "-" + extension, url + "." + extension, 125000)
    key = "tds-" + day
    request(
        key + "-info", url + ".ascii?name_station,lon,lat,h,time%5B0:10:480%5D", 130000
    )
    request(
        key + "-binary", url + ".dods?name_station,lon,lat,h,time%5B0:10:480%5D", 130000
    )


if __name__ == "__main__":
    main()
