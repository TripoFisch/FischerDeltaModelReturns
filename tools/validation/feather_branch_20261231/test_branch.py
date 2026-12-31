"""Guard the companion verification window, source hashes and progress decisions."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lock_branch import check_sources,gate
from verify_branch import validate,report,HALF


class Verify(unittest.TestCase):
    def test_future_and_digest(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        sources = check_sources()
        start = gate.FIRST+60
        data = dict(previous_digest="prior",previous_lock=start+30,issue=gate.CUT,published=start,
                    source_registration=gate.sha(gate.encode(sources)))
        blob = gate.encode(data)
        (root/"predictions.json").write_bytes(blob)
        receipt = dict(data,type="prospective-branch",locked=start+60,source=sources,
                       sha256=gate.sha(blob),preissue={"sealed":gate.CUT-30})
        f = root/"receipt.json"
        f.write_bytes(gate.encode(receipt))
        when = start+HALF
        with patch("time.time",return_value=when):
            self.assertEqual(validate(root,gate.sha(blob),when)[0],data)
            for cutoff in (when-1,when+1):
                with self.assertRaises(ValueError):
                    validate(root,gate.sha(blob),cutoff)
            with self.assertRaises(ValueError):
                validate(root,"other",when)
            for key,bad in (("previous_lock",start+5),("locked",gate.STOP),
                            ("type","prospective"),("source",{})):
                f.write_bytes(gate.encode(dict(receipt,**{key:bad})))
                with self.assertRaises(ValueError):
                    validate(root,gate.sha(blob),when)

    def test_missing_and_rmse(self):
        self.assertTrue(all(item[-1]=="pending or insufficient" for item in report([])))
        rows=[dict(panel="private",window="day1",method=m,rmse=x,mae=y,usable=True)
              for m,x,y in (("change",2.,1.),("hold",3.,2.),("branch",1.5,1.2))]
        outcomes = list(report(rows))
        self.assertEqual(outcomes[0][-1],"pass")
        self.assertEqual(outcomes[1][-1],"fail")
        self.assertEqual(outcomes[2][-1],"pending or insufficient")


if __name__=="__main__":
    unittest.main()
