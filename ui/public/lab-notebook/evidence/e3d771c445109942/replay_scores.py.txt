"""Replay the four original short-lead scores offline from preserved evidence."""

import json
import sqlite3
import sys
import zipfile
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from fdmr_runner import tidal_scores as ts
import recover


def run(inputs, results, data):
    (data / "store/ledger").mkdir(parents=True)
    with zipfile.ZipFile(inputs / "capture.zip") as z:
        z.extractall(data)
    with zipfile.ZipFile(inputs / "gauge.zip") as z:
        cutoff = json.loads(z.read("cutoff.json"))
        for cfg in sorted(
            (Path(__file__).resolve().parents[4] / "regions").glob(
                "*/tidal_scores.toml"
            )
        ):
            region = cfg.parent.name
            gauges = ts.gauges_for(cfg.parent)
            with closing(
                sqlite3.connect(data / "store/ledger" / (region + ".sqlite"))
            ) as receipts:
                receipts.executescript("""
                    CREATE TABLE cycles (cycle,kind,made);
                    CREATE TABLE publication_receipts (cycle,kind,published);
                """)
                for row in json.loads(z.read(region + "-receipts.json")):
                    receipts.execute(
                        "INSERT INTO cycles VALUES (?,'live',?)",
                        (row["issue"], json.dumps({"publication_token": row["token"]})),
                    )
                    receipts.execute(
                        "INSERT INTO publication_receipts VALUES (?,'live',?)",
                        (row["issue"], row["published"]),
                    )
                receipts.commit()
            with (
                closing(sqlite3.connect(":memory:")) as store,
                closing(ts.archive(data, region)) as db,
            ):
                store.executescript("""
                    CREATE TABLE obs(series_id,t,value,qualifier);
                    CREATE TABLE series(id,source,site,parameter,unit);
                """)
                for i, (src, site, quantity, unit, rows) in enumerate(
                    json.loads(z.read(region + ".json"))
                ):
                    if site in {g.site for g in gauges}:
                        store.execute(
                            "INSERT INTO series VALUES (?,?,?,?,?)",
                            (i, src, site, quantity, unit),
                        )
                        store.executemany(
                            "INSERT INTO obs VALUES (?,?,?,?)", [(i, *r) for r in rows]
                        )

                def radar(url, **kwargs):
                    code = url.split("code=")[1].split("&")[0]
                    return json.loads((inputs / f"fore-{code}.json").read_bytes())

                ts.refresh_radar(db, gauges, cutoff, radar)
                accepted = [
                    p.parent.name
                    for p in (data / region).glob("*/index.json")
                    if recover.capture(db, data, region, gauges, p.parent)
                ]
                if len(accepted) != 1:
                    raise ValueError(accepted)
                report = ts.score(db, store, region, cutoff, gauges)
                for st in report["stations"]:
                    s = st["scores"]["short"] or st["scores"]["recovered"]
                    print(
                        region,
                        accepted[0],
                        st["site"],
                        (
                            s["n"],
                            s["rmse"],
                            s["latest"]["reading"],
                            s["latest"]["forecast"],
                        )
                        if s
                        else None,
                    )
                    if bool(s) != (st["site"] != "ista") or any(
                        st["scores"][k] for k in ["medium", "long", "next_day"]
                    ):
                        raise ValueError(st)
                (results / (region + "-scores.json")).write_text(
                    json.dumps(report, indent=2, allow_nan=False) + "\n",
                    encoding="utf8",
                )


if __name__ == "__main__":
    with TemporaryDirectory() as scratch:
        run(Path(sys.argv[1]), Path(sys.argv[2]), Path(scratch))
