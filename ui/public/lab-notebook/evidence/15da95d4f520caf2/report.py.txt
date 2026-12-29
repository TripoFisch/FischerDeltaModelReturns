"""Collect the matched laboratory results, including refinement and balance."""
from pathlib import Path
import json
import numpy as np
import pandas as pd


OLD = Path("../wake-transport")


def report():
    scores = []
    turns = []
    ledger = []
    delta = []
    for case in pd.read_csv(OLD/"runs.csv").itertuples():
        r = case.run
        for step in (4,8):
            prefix = f"r{r}-s{step}"
            data = json.loads(Path(prefix+"-balance.json").read_text())
            records = data["records"]
            scores.append(pd.read_csv(prefix+"-scores.csv"))
            turns.append(pd.read_csv(prefix+"-turns.csv").rename(
                columns={"method":"law"}).assign(run=r,steps=step))
            for name,a in records.items():
                ledger.append(dict(run=r,steps=step,law=name,**data["grid"],**a))
                assert "failed_frame" not in a
                if step==8:
                    def values(s):
                        return np.load(f"r{r}-s{s}/{name}.npy",mmap_mode="r")[case.n:]
                    diff = values(8)-values(4)
                    delta.append(dict(run=r,law=name,n=diff.size,maximum=abs(diff).max(),
                                      rms=np.sqrt(np.mean(diff**2))))
    controls = ["fixed","bulk","return"]
    for label,items in [("scores",scores),("turns",turns)]:
        earlier = pd.read_csv(OLD/(label+".csv"))
        table = pd.concat(items+[earlier[earlier.law.isin(controls)]],ignore_index=True)
        keys = ["run","steps","zone","cut" if label=="scores" else "toward"]
        assert (table.groupby(keys).law.nunique()==8).all()
        for field in (["n","actual"] if label=="scores" else ["observed"]):
            assert (table.groupby(keys)[field].nunique()==1).all()
        assert not table.duplicated(keys+["law"]).any()
        table.to_csv("tank-"+label+".csv",index=False,float_format="%.10g")
    for label,items in [("balance",ledger),("delta",delta)]:
        pd.DataFrame(items).to_csv("tank-"+label+".csv",index=False,float_format="%.10g")


if __name__=="__main__":
    report()
