"""Each request covers at most two hours around a declared observation."""

from datetime import datetime, timezone, timedelta
from urllib.parse import urlencode
from sources216 import YEARS, API, SITE, CACHE, fetch, catalog


def intervals():
    for year in YEARS:
        candidates, receipt = catalog(year)
        for obj in candidates:
            assert obj["id"][10:16] == "044033"
            t = datetime.fromisoformat(obj["properties"]["datetime"])
            yield obj["id"], t


def url(t):
    assert t.year in YEARS and 1 <= t.month <= 5 and t.tzinfo is not None
    dates = [
        (t + timedelta(minutes=i))
        .astimezone(timezone.utc)
        .strftime("%Y-%m-%dT%H:%M:%SZ")
        for i in (-45, 45)
    ]
    assert all(d[:7] >= f"{t.year}-01" and d[:7] <= f"{t.year}-05" for d in dates)
    return (
        API
        + "continuous/items?"
        + urlencode(
            dict(
                monitoring_location_id=SITE,
                datetime="/".join(dates),
                limit=300,
                f="json",
            )
        )
    )


def key(t):
    return CACHE / (t.strftime("instant-%Y%m%d-%H%M") + ".json")


def get(t):
    data = fetch(url(t), key(t), 600_000)
    assert not any(link["rel"] == "next" for link in data["links"])
    return [row["properties"] for row in data["features"]]


if __name__ == "__main__":
    a = list(intervals())
    print("total", len(a), a[0], a[-1], flush=True)
    for label, t in a[:1]:
        try:
            data = get(t)
            print("query", len(data), sorted(set(r["parameter_code"] for r in data)))
            if data:
                print(data[0])
        except (AssertionError, OSError, ValueError) as e:
            print(type(e).__name__, getattr(e, "code", None))
    for name in (
        "monitoring-locations/schema",
        "monitoring-locations/queryables",
        "monitoring-locations",
    ):
        try:
            item = fetch(
                API + name + "?f=json",
                CACHE / ("station-" + name.replace("/", "-") + ".json"),
            )
            obj = item.get("properties", {})
            print(name, obj.get("altitude"), len(item))
        except (AssertionError, OSError, ValueError) as e:
            print(type(e).__name__, getattr(e, "code", None))
