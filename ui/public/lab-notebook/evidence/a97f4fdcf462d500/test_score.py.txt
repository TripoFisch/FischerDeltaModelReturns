"""Small synthetic checks for lead dates, eligibility, observations and station counts."""
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

import score

START = 10 * score.DAY
END = START + 30 * score.DAY
VERSION = ("example", "code", "region", "calibration")


def station(name, reach="bay"):
    return score.Site(reach, "source", name, name, "discharge", "gauge")


def sample(issued, day, error=1.0, value=5):
    t = issued + day * score.DAY
    return score.Sample(issued, day, t, t, error, value)


class Scoring(unittest.TestCase):
    def test_day_boundaries(self):
        for lead, expected in [(0, 0), (1, 1), (score.DAY, 1), (score.DAY + 1, 2),
                               (14 * score.DAY, 14), (14 * score.DAY + 1, 15)]:
            self.assertEqual(score.lead(START + lead, START), expected)

    def test_no_replacement_while_waiting(self):
        first = score.Offer(START, START, VERSION, [])
        later = score.Offer(START + 1, START, VERSION, [sample(START + 1, 1)])
        a, b = station("A"), station("A", "delta")
        result = score.tabulate({a, b}, [(b, later), (a, first)], END)
        self.assertEqual(result["coverage"], dict(configured=1, forecast=1, matched=0, mature=0))
        self.assertEqual(result["measures"], [])

    def test_maturity_and_gaps(self):
        a = station("A")
        offers = [(a, score.Offer(t, t, VERSION, [sample(t, i) for i in range(1, n + 1)]))
                  for t, n in [(START, 14), (START + score.DAY, 13), (END - score.DAY, 1)]]
        result = score.tabulate({a}, offers, END)
        full, short = result["measures"]
        self.assertTrue(full["complete"])
        self.assertEqual(full["total"]["pairs"], 14)
        self.assertEqual(short["total"]["pairs"], 14)
        self.assertIsNone(short["days"][-1]["error"])
        self.assertFalse(short["complete"])

    def test_pooling_and_zero(self):
        first = sample(START, 2, 10, 0)
        second = sample(START + score.DAY, 1, 50, -500)
        result = score.summarize({station("A"): [first, second],
                                  station("B"): [sample(START, 1, 100, 200)]}, [10, 50, 100], True)
        self.assertEqual(result["hits"], [1, 2, 3])
        self.assertEqual(result["pairs"], 3)
        self.assertEqual(result["targets"], 2)
        self.assertEqual(result["relative"], {"hits": 1, "pairs": 2})
        self.assertAlmostEqual(result["error"], ((1300 ** 0.5) + 100) / 2)

    def test_only_verified_forecasts(self):
        """Two targets are near one reading. Ignore past readings, stale issue and DSM2 in the Delta."""
        with TemporaryDirectory() as tmp:
            store = Path(tmp)
            (store / "ledger").mkdir()
            db = sqlite3.connect(store / "ledger" / (score.BAY + ".sqlite"))
            db.executescript("""
                CREATE TABLE points(id,reach,source,site,parameter,field,name,relation);
                CREATE TABLE cycles(cycle,kind,recorded,made);
                CREATE TABLE publication_receipts(cycle,kind,published);
                CREATE TABLE predictions(cycle,kind,point,t,value);
                INSERT INTO points VALUES(1,'delta','usgs','A','discharge','flow','A',NULL);
            """)
            for j, kind in enumerate(("live:ours", "live", "hindcast", "live:ours")):
                issue = START + j * score.HALF
                db.execute("INSERT INTO cycles VALUES(?,?,?,?)", (issue, kind, issue, json.dumps({"version": "ours"})))
                if j != 3:
                    db.execute("INSERT INTO publication_receipts VALUES(?,?,?)", (issue, kind, issue + 10))
                for delta in (5, 100, 3600, 7200):
                    db.execute("INSERT INTO predictions VALUES(?,?,?,?,?)", (issue, kind, 1, issue + delta, 2))
            db.commit()
            db.close()
            obs = sqlite3.connect(store / "fdmr.sqlite")
            obs.executescript("""
                CREATE TABLE series(id,source,site,parameter,unit);
                CREATE TABLE obs(series_id,t,value,qualifier);
                INSERT INTO series VALUES (1,'usgs','A','discharge','m3/s');
            """)
            for delta in (10, 5400):
                obs.execute("INSERT INTO obs VALUES(1,?,1,NULL)", (START + delta,))
            obs.commit()
            obs.close()
            audit = score.Counter()
            results = list(score.entries(store, score.BAY, START, END, set(), audit))
            self.assertEqual(len(results), 1)
            self.assertEqual(audit["reusedWithinIssue"], 1)
            self.assertEqual(len(results[0][1].samples), 1)
            self.assertEqual(results[0][1].samples[0].target, START + 3600)


if __name__ == "__main__":
    unittest.main()
