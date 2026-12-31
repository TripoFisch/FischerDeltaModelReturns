"""Run against the frozen trial, using disposable ledgers only."""
from pathlib import Path
import sys
import tempfile

import numpy as np

from supplement import CLOCK, START, END, HERE, issue, read, save, score


def exercise(base,cycle,inputs,trial):
    issue(base,cycle,inputs,trial,verify=True)
    forecast=read(trial/"predictions.json")
    seal=read(HERE/"sealed.json")
    for count in (0,1,268,269,336):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            summary=dict(latest_capture=END,issue=seal["parent"])
            save(root/"score.json",summary)
            values={int(t):dict(saved_at=int(t),value=forecast["points"]["6"][i])
                    for i,t in enumerate(CLOCK[:count])}
            save(root/"ledger.json",{"HBP":{"ec":{"initial":values}}})
            score(base,trial,root,root/"score-new.json")
            result=read(root/"score-new.json")
            assert result["observed"]==count and set(result["results"])=={"6","7"}
            for group in result["results"].values():
                assert len(group)==5
                for row in group.values():
                    assert row["matched"]==count and (row["improves"] is None)==(count<269)
            if count:
                assert result["results"]["6"]["channels"]["candidate"]["rms"]==0.
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory)
        save(root/"score.json",dict(latest_capture=END,issue=seal["parent"]))
        values={int(CLOCK[0]):dict(saved_at=START,value=1.)}
        save(root/"ledger.json",{"HBP":{"ec":{"initial":values}}})
        try:
            score(base,trial,root,root/"invalid.json")
        except ValueError as e:
            assert "vintage" in str(e)
        else:
            raise AssertionError("future observation was accepted")
    np.testing.assert_array_equal(forecast["clock"],CLOCK)


if __name__=="__main__":
    exercise(*map(Path,sys.argv[1:]))
