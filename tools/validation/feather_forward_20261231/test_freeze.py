"""Verification must reject rehearsals, changed digests and immature targets."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import freeze
from verify_forward import validate, table, HALF, STEP


class Gate(unittest.TestCase):
    def test_clocks_hash_and_rehearsal(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            issue, publication = freeze.CUT, freeze.FIRST+20
            stamp = publication+100
            data = freeze.encode(dict(issue=issue,published=publication))
            p = parent/"predictions.json"
            p.write_bytes(data)
            digest = freeze.sha(data)
            r = dict(issue=issue,published=publication,locked=stamp,sha256=digest,
                     preissue={"sealed":issue-1},source=freeze.source_hashes(),type="prospective")
            proof = parent/"receipt.json"
            proof.write_bytes(freeze.encode(r))
            with patch("time.time",return_value=stamp+300):
                self.assertEqual(validate(parent,digest,stamp+300)[1],stamp)
                for t in (stamp, stamp+301):
                    with self.assertRaises(ValueError):
                        validate(parent,digest,t)
                with self.assertRaises(ValueError):
                    validate(parent,"wrong",stamp+10)
                p.write_bytes(data+b" ")
                with self.assertRaises(ValueError):
                    validate(parent,digest,stamp+10)
                p.write_bytes(data)
                proof.write_bytes(freeze.encode(dict(r,type="rehearsal")))
                with self.assertRaises(ValueError):
                    validate(parent,digest,stamp+10)

    def test_excluded_past_and_cutoff(self):
        t = list(range(STEP,28*HALF+1,STEP))
        pub = 2000
        stamp = 3000
        body = dict(issue=0,published=pub,forecast=dict(times=t,FSB_hold=[5.]*len(t),GRL_hold=[5.]*len(t)),
                    provider=[[s,5.] for s in t[:36]],
                    official={site:[[s,4.] for s in t] for site in ("FSB","GRL")})
        readings = {key: {s:(4. if s>stamp else 5.e7) for s in t} for key in ("FSB","GRL")}
        self.assertEqual(list(table(body,stamp,pub+HALF-1,readings)),[])
        data = list(table(body,stamp,pub+HALF,readings))
        self.assertGreater(len(data),0)
        for r in data:
            self.assertGreater(r["first_epoch"], stamp)
            self.assertLessEqual(r["last_epoch"],pub+HALF)
            if r["panel"] == "source":
                self.assertFalse(r["usable"])
                self.assertIsNone(r["rmse"])
            else:
                self.assertTrue(r["usable"])
                self.assertAlmostEqual(r["rmse"],0. if r["method"]=="published" else 1.)

    def test_insufficient_daily_support(self):
        t = list(range(STEP,28*HALF+1,STEP))
        body = dict(issue=0,published=1,forecast=dict(times=t,FSB_hold=[1.]*len(t),GRL_hold=[1.]*len(t)),
                    provider=[[s,2.] for s in t],official={site:[[s,1.] for s in t] for site in ("FSB","GRL")})
        obs = {site:{s:1. for s in t if s>2*HALF} for site in ("FSB","GRL")}
        data = list(table(body,10,28*HALF+1,obs))
        self.assertTrue(any(r["usable"] and r["window"]=="days8_14" for r in data))
        self.assertTrue(all(not r["usable"] for r in data if r["window"]=="all14"))


if __name__ == "__main__":
    unittest.main()
