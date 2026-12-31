"""Verify the registered prospective safeguards without accessing future observations."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

import lock
import score


class Controls(unittest.TestCase):
    def test_timing(self):
        latest=lock.START+180
        r=dict(type="prospective",published=latest,issue=latest-200,locked=latest+3,
               code={"score.py":lock.digest(Path(score.__file__).read_bytes())})
        data=dict(issue=r["issue"],published=r["published"])
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            b=lock.encode(data)
            r["sha256"]=lock.digest(b)
            (p/"predictions.json").write_bytes(b)
            (p/"receipt.json").write_bytes(lock.encode(r))
            self.assertEqual(score.validate(p,r["sha256"],latest+3600)[0],data)
            with self.assertRaises(ValueError):
                score.validate(p,r["sha256"],latest)
            with self.assertRaises(ValueError):
                score.validate(p,"wrong",latest+3600)
            (p/"predictions.json").write_bytes(b+b' ')
            with self.assertRaises(ValueError):
                score.validate(p,r["sha256"],latest+3600)
            (p/"predictions.json").write_bytes(b)
            for updates in (dict(type="rehearsal"),dict(locked=lock.STOP)):
                (p/"receipt.json").write_bytes(lock.encode(dict(r,**updates)))
                with self.assertRaises(ValueError):
                    score.validate(p,r["sha256"],lock.STOP+3600)

    def test_history(self):
        t=np.arange(-600,1)*3600
        y=2+np.sin(2*np.pi*t/(12*3600))
        targets=np.arange(100)*3600
        p=lock.station(t,y,0,targets,np.ones(100))
        np.testing.assert_allclose(p["forecasts"]["gradual"],p["forecasts"]["tide"])
        with self.assertRaises(ValueError):
            lock.station(t+1,y,0,targets,np.ones(100))
        self.assertIsNone(lock.station(t-7*3600,y,0,targets,np.ones(100)))

    def test_no_early_pairs_or_incomplete_fortnight(self):
        pub=lock.START+60
        locked=pub+100
        axis=pub+np.array([100,200,3600,7200,10800])
        row=dict(cohort="strict",param="salinity",source="test",site="sample",limits=[0,3],
                 forecast={name:[500,1,1,2,3] for name in ("hold","issued","DSM2","gradual")},
                 targets=axis.tolist())
        case=dict(rows=[row],issue=pub-100,published=pub)
        mt=pub+np.array([100,200,3500,7200,10800])
        with patch.object(score.contest,"_Observations") as obs, patch.object(score.ledger,"_readings") as readings:
            obs.return_value.unit.return_value="psu"
            readings.return_value=("salinity",mt,np.array([10.,1.,1.,2.,3.]))
            (_,summary),coverage=score.verify(case,locked,None,pub+7200)
        self.assertTrue(summary)
        self.assertFalse(next(iter(coverage.values()))["complete"])
        self.assertTrue(all(r["rmse"]==0 and r["pairs"]==3 for r in summary))
        self.assertFalse(any(r["block"]=="full" for r in summary))

    def test_duplicate_reading_and_complete_elapsed_days(self):
        pub=lock.START+30
        locked=pub+120
        times=np.array([pub+d*86400+3600 for d in range(14)])
        row=dict(cohort="strict",param="salinity",source="test",site="sample",limits=[0,3],
                 forecast={name:[2]*15 for name in ("hold","issued","DSM2","gradual")},
                 targets=[int(times[0]-60),*times])
        case=dict(rows=[row],issue=pub-300,published=pub)
        with patch.object(score.contest,"_Observations") as obs, patch.object(score.ledger,"_readings") as readings:
            obs.return_value.unit.return_value="psu"
            readings.return_value=("salinity",times,np.full(14,2.))
            (_,summary),coverage=score.verify(case,locked,None,pub+14*86400)
        self.assertTrue(next(iter(coverage.values()))["complete"])
        self.assertEqual(next(r["pairs"] for r in summary if r["block"]=="full"),14)


if __name__=="__main__":
    unittest.main()
