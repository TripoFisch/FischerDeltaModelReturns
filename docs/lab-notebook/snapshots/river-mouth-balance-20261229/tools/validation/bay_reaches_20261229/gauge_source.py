"""An independent set of public event conductivity records. No future input is forecast."""

import hashlib, json, sys, time
from datetime import datetime, timedelta
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
from sherman import HERE, SCR, save

ids = [
    "OH4 VCU OBI MDM PPT",
    "PCT CSE EMM ANH JER",
    "HOL MAL GZL HUN BDL",
    "MSL NSL SSI TSL RVB",
    "LIB GSS SRH FAL DSJ",
    "TRN VIC WCI ORI ORM",
    "ORX UNI OLD TWA DGL",
    "GLE GLC MRU MTB TPP",
    "MSD SJG RRI",
]
starts = ["2017-04-01", "2017-09-01", "2022-04-01", "2022-09-01"]
sites = " ".join(ids).split()
assert len(sites) == len(set(sites)) == 43
folder = SCR / "antecedent"
folder.mkdir(exist_ok=True)
ledger = HERE / "gauge-records.json"


def collect():
    rows = json.loads(ledger.read_bytes()) if ledger.exists() else {}
    for d in starts:
        issue = datetime.fromisoformat(d)
        for j, codes in enumerate(ids):
            name = d + "-" + str(j)
            if name in rows:
                continue
            path = folder / (name + ".json")
            url = (
                "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
                + urlencode(
                    {
                        "Stations": codes.replace(" ", ","),
                        "SensorNums": 100,
                        "dur_code": "E",
                        "Start": (issue - timedelta(days=29)).date(),
                        "End": (issue + timedelta(days=14)).date(),
                    }
                )
            )
            record = dict(
                file=path.name,
                stations=codes.split(),
                start=d,
                url=url,
                at=int(time.time()),
            )
            try:
                with urlopen(
                    Request(
                        url,
                        headers={"User-Agent": "Sturgeon-2.1.3 public gauge research"},
                    ),
                    timeout=45,
                ) as res:
                    b = res.read(6500001)
                if len(b) > 6500000:
                    raise ValueError("oversize")
                r = json.loads(b)
                if not isinstance(r, list):
                    raise ValueError("response shape")
                if not all(v["stationId"] in record["stations"] for v in r):
                    raise ValueError("location mismatch")
                record.update(
                    sha256=hashlib.sha256(b).hexdigest(), size=len(b), n=len(r)
                )
                path.write_bytes(b)
            except HTTPError as e:
                if e.code in (403, 429):
                    raise
                record.update(skip=str(e))
            except (OSError, ValueError, KeyError) as e:
                record.update(skip=type(e).__name__)
            rows[name] = record
            save(ledger.name, rows)
            time.sleep(6)
    print(len(rows), sum("sha256" in r for r in rows.values()))


if __name__ == "__main__":
    collect()
