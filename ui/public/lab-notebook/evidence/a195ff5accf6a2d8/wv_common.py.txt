"""Frozen Gridley window and public Copernicus scene metadata."""

import json
import os
import re
import time
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import requests
from gl_source import BIO, ROOT, digest
from gl_source import read as old
from rasterio.warp import transform_bounds
from shapely.geometry import box, shape

HERE = Path(__file__).resolve().parent
SCR = Path(os.environ["SCR"])
VAL = HERE.parent
GL = VAL / "bay_feather_ledger_20261229"
BBOX = (615720, 4357520, 617320, 4359120)
SITE = (616522.0565093299, 4358329.79927553)
GEO = transform_bounds("EPSG:32610", "EPSG:4326", *BBOX)
CAT = "https://earth-search.aws.element84.com/v1/search"
SOURCE = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
BANDS = ("green", "nir", "scl")
PERIODS = (
    ("calibration", "2024-05-19", "2024-07-31", 8),
    ("before", "2026-05-19", "2026-06-02", 2),
    ("disputed", "2026-06-11", "2026-06-24", 3),
    ("after", "2026-06-25", "2026-07-31", 5),
)
REFERENCE = old("water-check", BIO)
SENSOR = old("identity", BIO)["GRL"]
PLAN = {
    "banks-plan.md": "383878c7426184389ad53f4839f285680ae1aba991099bd218b2779759203880",
    "anomaly-plan.md": "7ca3009a939e09cffa0c2cbcff933a8b9e2c9aad38040b25bcc69171a0b06a63",
    "control-plan.md": "5fab8843538c37c93bdf2467fca853f2072de40c4f42bc71276a91bca21057c4",
    "scope-plan.md": "d1ad611fbf0beecea368f810c05933595f74f076f70dbfaa843a654a13d34ce8",
    "sensitivity-plan.md": "5baae6d9f33748a8db5deae9d3b3efc5d3e46dcb1b74c526acc9c1b0c27c4869",
    "shape-plan.md": "0a3c85747837cc1eaf74f6800927f4673bfe299040aad086f737370206826eee",
    "timing-plan.md": "8068f9edd232f68ac76978544d498c19e2436b1977b2d935ddb273864dd1b131",
}
CAP = 300_000_000


def read(k):
    return json.loads((HERE / (k + ".json")).read_bytes())


def put(k, value):
    (HERE / (k + ".json")).write_text(
        json.dumps(value, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def meta(q):
    return {"bytes": len(q), "sha256": sha256(q).hexdigest()}


def stamp(text):
    return datetime.fromisoformat(text).timestamp()


def request(y):
    assert y in (2024, 2026)
    opts = {
        "collections": "sentinel-2-l2a",
        "bbox": ",".join(map(str, GEO)),
        "datetime": f"{y}-05-19T00:00:00Z/{y}-07-30T23:59:59Z",
        "limit": 90,
    }
    return requests.Request("GET", CAT, params=opts).prepare().url


def catalogs():
    for y in (2024, 2026):
        p = SCR / f"catalog-{y}.json"
        if p.exists():
            continue
        time.sleep(2)
        with requests.get(
            request(y), allow_redirects=False, stream=True, timeout=40
        ) as r:
            r.raise_for_status()
            assert r.status_code == 200
            data = r.raw.read(4_000_001, decode_content=True)
            assert len(data) <= 4_000_000
            items = json.loads(data)
            assert items["numberMatched"] == len(items["features"])
            p.write_bytes(data)
            p.with_suffix(".receipt").write_text(
                json.dumps(
                    meta(data)
                    | {"url": request(y), "retrieved": datetime.now(UTC).isoformat()}
                )
                + "\n"
            )
            print(y, len(data), len(items["features"]), flush=True)


def choose():
    sources = {}
    complete = []
    chosen = []
    rejected = []
    for y in (2024, 2026):
        p = SCR / f"catalog-{y}.json"
        r = json.loads(p.with_suffix(".receipt").read_bytes())
        assert r["url"] == request(y) and r["sha256"] == digest(p)
        available = json.loads(p.read_bytes())["features"]
        sources[str(y)] = r | {"candidates": len(available)}
        for f in available:
            scene = f["id"]
            q = f["properties"]
            date = q["datetime"]
            assert date.startswith(str(y))
            if not re.fullmatch(
                "S2[A-D]_10SFJ_[0-9]{8}_[0-9]+_L2A", scene
            ) or not shape(f["geometry"]).covers(box(*GEO)):
                rejected.append(scene)
                continue
            urls = {n: f["assets"][n]["href"] for n in BANDS}
            for url in urls.values():
                assert (
                    url.startswith(SOURCE)
                    and url.endswith(".tif")
                    and "?" not in url
                    and ".." not in url
                )
            complete.append(
                {
                    "id": scene,
                    "timestamp": date,
                    "cloud": q["eo:cloud_cover"],
                    "assets": urls,
                }
            )
    complete.sort(key=lambda w: (w["cloud"], w["timestamp"], w["id"]))
    history = []
    for tag, start, end, count in PERIODS:
        left = stamp(start + "T00:00:00Z")
        span = stamp(end + "T00:00:00Z") - left
        for j in range(count):
            bucket = [
                v
                for v in complete
                if int((stamp(v["timestamp"]) - left) * count // span) == j
            ]
            history.append(
                {"group": tag, "bin": j, "candidates": [q["id"] for q in bucket]}
            )
            if bucket:
                chosen.append(bucket[0] | {"group": tag, "bin": j})
    assert len(chosen) <= 18 and len({r["timestamp"][:10] for r in chosen}) == len(
        chosen
    )
    return {
        "sources": sources,
        "bounds": BBOX,
        "geographic": GEO,
        "all": len(complete),
        "rejected": rejected,
        "bins": history,
        "chosen": chosen,
    }


def prior():
    paths = [
        GL / "evaluated.json",
        GL / "stage.json",
        GL / "heat.json",
        GL / "gl_source.py",
        BIO / "water-check.json",
        BIO / "identity.json",
    ]
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}


def seal():
    assert not (HERE / "pre.json").exists() and not any(SCR.iterdir())
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    put(
        "pre",
        {
            "files": files,
            "host_plans": PLAN,
            "requests": [request(y) for y in (2024, 2026)],
            "dependencies": prior(),
        },
    )


def check():
    s = read("pre")
    assert s["dependencies"] == prior() and s["host_plans"] == PLAN
    for k, h in s["files"].items():
        assert digest(HERE / k) == h, k


def select():
    check()
    s = choose()
    put("chosen", s)
    print(
        s["sources"]["2024"]["candidates"], s["sources"]["2026"]["candidates"], s["all"]
    )
    print([(q["id"], q["group"]) for q in s["chosen"]])


if __name__ == "__main__":
    import sys

    {"seal": seal, "check": check, "catalogs": catalogs, "select": select}[
        sys.argv[1]
    ]()
