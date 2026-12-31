"""Clock and identity tests for the private Yolo packet."""
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from score_cache import compare, measured
from seal import DAY, FIRST, LEDGER, digest, public_packet, seal, sha


class Tests(unittest.TestCase):
    def test_strict_lock(self):
        targets = [FIRST+h*3600 for h in range(1,337)]
        vals = [4.]*len(targets)
        row = dict(issue=FIRST, pub=FIRST, targets=targets,
                   forecast={k: vals for k in ("two_handover","surge","issued","hold","publishedHold")})
        series = {t:4. for t in targets}
        scores = compare(row, targets[0], series, FIRST+DAY)
        self.assertEqual(scores["first"]["original"], 24)
        self.assertEqual(scores["first"]["priorToLock"], 1)
        self.assertEqual(scores["first"]["pairs"], 23)
        self.assertTrue(scores["first"]["sufficient"])
        self.assertFalse(scores["first"]["beatsAll"]["surge"])
        self.assertNotIn("mature", scores)
        missing = compare(row, targets[5], series, FIRST+DAY)["first"]
        self.assertFalse(missing["sufficient"])

    def test_observation_availability(self):
        db = sqlite3.connect(":memory:")
        try:
            db.executescript("""CREATE TABLE series(id,source,site,parameter,unit);
                CREATE TABLE obs(series_id,t,value,qualifier,fetched_at);
                INSERT INTO series VALUES (1,'usgs','x','discharge','m3/s');
                INSERT INTO obs VALUES (1,100,1.,'Approved',110);
                INSERT INTO obs VALUES (1,101,3.,'Approved',110);
                INSERT INTO obs VALUES (1,102,4.,'Approved',112);
                INSERT INTO obs VALUES (1,103,5.,'Denied',110);""")
            data = measured(db, dict(source="usgs",site="x"), 100, 105, 110)
            self.assertEqual(data, {101:3.})
        finally:
            db.close()

    def test_packet_changed(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            f = folder/LEDGER
            f.parent.mkdir(parents=True)
            f.write_bytes(b"packet")
            doc = dict(bytes=6, digest=digest({LEDGER:sha(f)}), request=dict(published=FIRST))
            (folder/"receipt.json").write_text(json.dumps(doc))
            self.assertEqual(public_packet(folder)[0], f)
            f.write_bytes(b"change")
            with self.assertRaises(ValueError):
                public_packet(folder)
            with self.assertRaises(ValueError):
                seal({}, dict(type="cache-rehearsal"), folder/"cache-0620")


if __name__ == "__main__":
    unittest.main()
