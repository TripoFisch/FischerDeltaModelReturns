"""Read only selected public daily agricultural weather in open historical windows."""

from urllib.parse import urlencode
from field_sources import public

SITE = "USC00042294"
META = "https://www.ncei.noaa.gov/access/services/data/v1?"


def packet(y):
    assert 2017 <= y <= 2023
    query = metaquery(y)
    return public(query, "station-" + str(y) + ".json", 1100000, ("www.ncei.noaa.gov",))


def metaquery(y):
    return META + urlencode(
        {
            "dataset": "daily-summaries",
            "stations": SITE,
            "startDate": str(y) + "-01-01",
            "endDate": str(y) + "-05-31",
            "dataTypes": "PRCP,EVAP,TMAX,TMIN",
            "format": "json",
            "includeAttributes": "true",
            "includeStationName": "true",
            "includeStationLocation": "true",
            "units": "metric",
        }
    )


if __name__ == "__main__":
    for y in range(2017, 2024):
        try:
            r, proof = packet(y)
            print(
                y,
                len(r),
                r[0]
                if r and y in (2017, 2023)
                else [sum(k in z for z in r) for k in ["EVAP", "PRCP", "TMIN", "TMAX"]],
            )
        except (ValueError, OSError, AssertionError, RuntimeError) as e:
            print(type(e).__name__, getattr(e, "code", None))
            break
