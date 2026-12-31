"""Hold the verification windows and receipt clocks separate."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_vernalis import HALF,DAY,H,STEP,gate,registered,scores,validate,verdict


class Controls(unittest.TestCase):
    def test_clocks_and_source(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            sources=registered()
            data=dict(station="11303500",issue=gate.CUT,published=gate.FIRST,
                      source_registration=gate.sha(gate.encode(sources)))
            blob=gate.encode(data)
            (root/"predictions.json").write_bytes(blob)
            proof=dict(data,type="prospective-vernalis",sha256=gate.sha(blob),source=sources,
                       locked=gate.FIRST+10,preissue={"sealed":gate.CAPTURE+30})
            output=root/"receipt.json"
            output.write_bytes(gate.encode(proof))
            mature=gate.FIRST+HALF
            with patch("time.time",return_value=mature):
                self.assertEqual(validate(root,gate.sha(blob),mature)[0],data)
                for cutoff in (mature-1,mature+1):
                    with self.assertRaises(ValueError):
                        validate(root,gate.sha(blob),cutoff)
                with self.assertRaises(ValueError):
                    validate(root,"bad",mature)
                for name,value in (("source",{}),("locked",gate.STOP),("type","rehearsal"),
                                   ("preissue",{"sealed":gate.CUT})):
                    output.write_bytes(gate.encode(dict(proof,**{name:value})))
                    with self.assertRaises(ValueError):
                        validate(root,gate.sha(blob),mature)

    def test_common_provider_hours(self):
        t=list(range(STEP,14*DAY+1,STEP))
        data=dict(times=t,issue=0,published=1500,forecast={"agreement":[2.]*len(t),"hold":[4.]*len(t)},
                  provider=[[i,3.] for i in t if i%H==0 and i<=3*DAY])
        obs={i:2. if i>4000 else 1.e6 for i in t}
        intervals=list(scores(data,4000,DAY+1500,obs))
        self.assertTrue(all(r["first_epoch"]>4000 for r in intervals))
        self.assertTrue(all(r["rmse"]==0. for r in intervals if r["method"]=="agreement"))
        native=[r for r in intervals if r["panel"]=="provider"]
        self.assertTrue(native and all(x["n"]==23 for x in native))
        self.assertFalse(any(r["period"]=="issued_span" for r in native))
        self.assertTrue(any(r["period"]=="issued_span" for r in scores(data,4000,3*DAY,obs)))
        data["provider"]=[]
        self.assertFalse(any(r["panel"]=="provider" for r in scores(data,4000,3*DAY,obs)))

    def test_unsupported_measurements(self):
        data=dict(times=list(range(STEP,14*DAY+1,STEP)),issue=0,published=1000,
                  forecast={"agreement":[3.]*1344},provider=[])
        rows=list(scores(data,1200,DAY+1000,{}))
        self.assertTrue(rows and all(not r["usable"] and r["rmse"] is None for r in rows))
        self.assertTrue(all(r[-1].startswith("pending") for r in verdict(rows)))


if __name__=="__main__":
    unittest.main()
