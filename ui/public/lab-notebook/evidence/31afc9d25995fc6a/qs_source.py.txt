"""Protected archival inputs for the event-frequency challenge."""

import json
import os
import re
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import requests
import tg_data
from mt_data import BIO, TS, digest
from tg_data import SITES

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TG = HERE.parent / "bay_thermal_gaps_20261229"
CACHE = Path(os.environ["SCR"])
ORIG = Path(os.environ["BIOCACHE"])
PLANS = {
    "between-plan.md": "577f56a40031da28136a63c9c91327b40b9d9e719c2976e3844bca1c32b4ad95",
    "envelope-plan.md": "662c95a636fd245287d8fbdd30e466444e8b9b8cd8c83856fe775c2235c07335",
    "exposure-plan.md": "a46a736aa8b200138b272b8d00550385bdc77dd2cb36dce189c1c450f932b355",
    "inventory-plan.md": "717ac5ad0acd61ceb0e2057e209bba99b7d39c6bd62db59b6dcba3974861ca8a",
    "issue-plan.md": "b4f5aececd9f51ccc05362f72ee353925f4fb7a6d890896ee219b9009a6dcf91",
    "link-plan.md": "0bf5d034e594ebdfe9be624e7023c444fe6e7edc038fa3e28f838cc2cd8ebb62",
    "outage-plan.md": "c8e0894e301f9077f18843392f8fc5071d989272dde8b87abc827e0aaa6c7846",
    "physics-plan.md": "6995551ff918c8531c8d6be015809a83abeda5933242ded466bbf3ebcd0f2f34",
    "restore-plan.md": "f1dee0ec44c628e70a6d86d3693b11cdc68aa149cb6d8e39f068694152fa37a7",
}
YEARS = (2023, 2024, 2026)
EVENT = ("KWK", "BND", "FTA", "FOW", "GRL", "FRA")
CAP = 2_100_000
API = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet"


def digest_data(v):
    from hashlib import sha256

    return sha256(v).hexdigest()


def read(k, d=HERE):
    return json.loads((d / (k + ".json")).read_bytes())


def save(k, data, freeze=False):
    raw = (
        json.dumps(data, allow_nan=False, indent=1, default=lambda a: a.tolist()) + "\n"
    )
    p = HERE / (k + ".json")
    if p.exists() and freeze:
        assert raw == p.read_text(), k
    else:
        p.write_text(raw)


def url(s, y):
    assert y in YEARS and s in EVENT
    return API + f"?Stations={s}&SensorNums=25&dur_code=E&Start={y}-05-12&End={y}-08-02"


def catalog():
    earlier = read("stations", BIO)
    rows = {}
    for name in SITES:
        s = name[:3]
        p = ORIG / ("station-" + s + ".bin")
        rec = earlier[s]
        assert digest(p) == rec["sha256"]
        t = p.read_text().splitlines()
        desc = [
            " ".join(re.sub("<[^>]+>", "", a).strip() for a in t[i + 1 : i + 7]).split()
            for i, row in enumerate(t)
            if "TEMPERATURE, WATER" in row
        ]
        assert all(z[0] == "25" for z in desc)
        available = [z[-1].strip("()") for z in desc]
        assert ("event" in available) == (s in EVENT)
        rows[s] = {"station": rec, "support": available}
    return rows


def deps():
    d = tg_data.deps()
    names = [
        TG / k
        for k in (
            "tg_data.py",
            "tg_forecast.py",
            "tg_gap.py",
            "fits.json",
            "gap-choice.json",
            "chosen.json",
        )
    ]
    names.extend([TS / f"source-{y}.json" for y in YEARS])
    names.append(BIO / "stations.json")
    d.update({p.relative_to(ROOT).as_posix(): digest(p) for p in names})
    return d


def earlier():
    data = tg_data.inputs()
    for s, r in catalog().items():
        data["BIOCACHE/station-" + s + ".bin"] = r["station"]["sha256"]
    for y in YEARS:
        name = f"raw-{y}.zip"
        data["TS/" + name] = read("receipts", TS)["separate"][name]
        raw = read(f"riffle-{y}", BIO)["E"]
        assert raw["url"] == url("FRA", y)
        data["BIOCACHE/" + raw["cache"]] = raw["sha256"]
    for key, h in data.items():
        k, name = key.split("/")
        assert digest(Path(os.environ[k]) / name) == h
    return data


def protocol():
    return {
        "host_plans": PLANS,
        "dependencies": deps(),
        "inputs": earlier(),
        "catalog": catalog(),
        "calls": {f"{s}-{y}": url(s, y) for y in YEARS for s in EVENT[:-1]},
        "cap": CAP,
    }


def seal(k):
    assert not (HERE / (k + ".json")).exists()
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    data = protocol()
    if k == "pre":
        assert not any(CACHE.iterdir())
    else:
        data["inputs"].update(
            {"SCR/" + p.name: digest(p) for p in sorted(CACHE.iterdir()) if p.is_file()}
        )
    save(k, {"files": files, **data}, True)


def check():
    saved = read("pre")
    assert saved == saved | protocol()
    for name, h in saved["files"].items():
        assert digest(HERE / name) == h, name


def fetch(y):
    check()
    assert y in YEARS
    data = read("pre")["calls"]
    dates = sorted(x for x in data if x.endswith(str(y)))
    for i, k in enumerate(dates):
        existing = list(CACHE.glob("*.receipt"))
        assert len(existing) < 15 and not any(
            json.loads(p.read_bytes())["status"] == 429 for p in existing
        )
        p = CACHE / (k + ".bin")
        meta = CACHE / (k + ".receipt")
        assert not p.exists() and not meta.exists()
        if i:
            time.sleep(5.0)
        info = {
            "url": data[k],
            "utc": datetime.now(UTC).isoformat(),
            "status": 0,
            "body": p.name,
        }
        body = b""
        try:
            with requests.get(
                data[k],
                stream=True,
                allow_redirects=False,
                timeout=(10, 60),
                headers={"User-Agent": "Sturgeon/2.1.3 research thermometer audit"},
            ) as resp:
                info.update(
                    status=resp.status_code, modified=resp.headers.get("Last-Modified")
                )
                raw = resp.raw.read(CAP + 1, decode_content=True)
                if len(raw) > CAP:
                    info["issue"] = "large"
                else:
                    body = raw
        except (OSError, requests.RequestException) as e:
            info["issue"] = type(e).__name__
        p.write_bytes(body)
        info.update(sha256=digest(p), bytes=len(body))
        meta.write_text(json.dumps(info, indent=1) + "\n")
        print(k, info["status"], info["bytes"], flush=True)
        if info["status"] in (429, 400, 401, 403, 404):
            raise RuntimeError("Stop on source restriction")
        if info["status"] == 200 and body:
            rows = json.loads(body)
            assert isinstance(rows, list)
            assert all(
                r["stationId"] == k[:3]
                and r["durCode"] == "E"
                and int(r["SENSOR_NUM"]) == 25
                for r in rows
            )


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["pre"]:
        seal("pre")
    elif args == ["end"]:
        check()
        seal("evaluated")
    elif args == ["check"]:
        check()
    elif args == ["dev"]:
        fetch(2023)
    elif args == ["checks"]:
        assert (HERE / "chosen.json").is_file()
        fetch(2024)
        time.sleep(5)
        fetch(2026)
    else:
        raise RuntimeError("pre, check, dev, checks or end")
