"""End-to-end archive test with synthetic later observations and temporary stores.

The inputs are test predictions. No sample here is an operational score.
"""
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory

from fdmr_runner import ledger, publish, tidal_scores as ts
from map_stations import MODELS

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "forecast_evidence_20261231"))
from score import tidal


def check(experiments, region, folder):
    reg = Path("regions") / region
    points = ts.gauges_for(reg)
    store = folder / "store"
    (store / "ledger").mkdir(parents=True)
    cycle = folder / "publish" / region / "trial"
    cycle.mkdir(parents=True)
    source = experiments / region / "latest"
    ref = json.loads((source / "reach.json").read_bytes())
    origin = ledger.stamp(ref["now"])
    cutoff = origin + 3667
    token = f"fixture-{region}"
    index = dict(now=ref["now"], publication_token=token, region=region,
                 cycle=cycle.name, reaches=[], release="fixture")
    publish.add_reach(cycle, source, index)
    (cycle / "index.json").write_text(json.dumps(index))
    with closing(ts.archive(folder, region)) as db:
        assert not ts.capture(db, folder, region, points, cycle)
        with closing(ledger.connect(store / "ledger" / (region + ".sqlite"))) as book, book:
            book.execute("INSERT INTO cycles VALUES(?, 'live', ?, ?)",
                         (origin, origin + 60, json.dumps(dict(publication_token=token))))
            book.execute("INSERT INTO publication_receipts VALUES(?, 'live', ?)", (origin, cutoff))
        assert ts.capture(db, folder, region, points, cycle)
        assert not ts.capture(db, folder, region, points, cycle)
        rows = db.execute("SELECT published, proof, predictions FROM issues").fetchall()
        assert len(rows) == 1 and rows[0][:2] == (cutoff, "receipt")
        data = json.loads(rows[0][-1])
    with closing(sqlite3.connect(store / "fdmr.sqlite")) as obs, obs:
        obs.executescript("""
        CREATE TABLE series(id,source,site,parameter,unit);
        CREATE TABLE obs(series_id,t,value,qualifier);
        """)
        for j, g in enumerate(points):
            forecasts = data[g.site]
            assert len(forecasts) == 1344
            assert forecasts[0][0] > cutoff and forecasts[-1][0] <= cutoff + 14*86400
            obs.execute("INSERT INTO series VALUES(?,?,?,'water_level','m')", (j, g.source, g.site))
            obs.execute("INSERT INTO obs VALUES(?,?,?,?)", (j, origin+3600, 888., g.qualifier))
            for i, (t, value) in enumerate(forecasts[:4]):
                obs.execute("INSERT INTO obs VALUES(?,?,?,?)", (j, t, value+.125, g.qualifier))
    with closing(ts.archive(folder, region)) as db:
        with db:
            db.execute("UPDATE issues SET proof='current'")
        assert not list(tidal(store, reg, origin, origin+6500, set(), Counter()))
        with db:
            db.execute("UPDATE issues SET proof='receipt'")
    inventory = set()
    offers = list(tidal(store, reg, origin, origin+6500, inventory, Counter()))
    assert len(inventory) == len(offers) == len(points)
    for site, offer in offers:
        assert site.role in ("independent", "section")
        assert len(offer.samples) == 3
        assert all(abs(s.error + 12.5) < 1e-6 for s in offer.samples)
    print(region, len(offers), "archived gauges verified")


if __name__ == "__main__":
    for region in MODELS:
        with TemporaryDirectory(dir=Path(sys.argv[1]).resolve()) as folder:
            check(Path(sys.argv[1]), region, Path(folder))
