"""Re-use the sealed controls and the unchanged gauge and QUAL scorer."""
import inspect
import json
from pathlib import Path
import shutil
import pandas as pd
from port_source import CASES, digest
import regional_scores
import os


def main():
    old = Path(os.environ["RESEARCH"])/"build"/"motion"
    sealed = Path(os.environ["VAL"])/"bay_layer_motion_20261229"/"motion-seal.json"
    records = json.loads(sealed.read_text())
    for c in CASES:
        for law in ("control","all"):
            stem = c+"-"+law
            src = old/"motion"/stem
            assert digest(src.with_suffix(".npz"))==records[stem]["sha256"]
            assert json.loads(src.with_suffix(".json").read_text())==records[stem]
            for ext in (".npz",".json"):
                shutil.copyfile(src.with_suffix(ext),Path("straining")/(stem+ext))
    src = inspect.getsource(regional_scores.score)
    before = '("control", "local", "confined", "passing", "localnear")'
    assert src.count(before)==1
    src = src.replace(before,'("control","all","neutral","opposite","always","stable")')
    ns = vars(regional_scores).copy()
    exec(compile(src,"<paired score>","exec"),ns)
    ns["score"]("straining")
    table = pd.read_csv("straining-stations.csv")
    scores = []
    for (band,mode),g in table.groupby(["band","method"]):
        e = g[g.excluded]
        q = g.error/g.raw-1
        scores.append(dict(method=mode,band=band,mean=100*q.mean(),median=100*q.median(),
                           losses=int((q>.05).sum()),max_change=100*q.max(),
                           hold=int((g.error<g.held).sum()),held_valid=g.held.count(),
                           out_hold=int((e.error<e.held).sum()),out_valid=e.held.count()))
    pd.DataFrame(scores).to_csv("straining-guard.csv",index=False,float_format="%.10g")
    summary = pd.read_csv("straining-summary.csv")
    print(summary.query('band=="whole"')[["method","PCT","mapped","hold","wins","firm",
          "wins_strict","model_pair","qual"]].round(5).to_string(index=False))
    print(pd.DataFrame(scores).query('band in ["whole","week2"]').round(6).to_string(index=False))
    a = pd.DataFrame(json.loads(Path("straining-seal.json").read_text())).T
    print(a[a.defect.notna()][["clipped","closure","defect","limit","mismatch",
                                "subcycles","residual"]].abs().max().to_string())


if __name__=="__main__":
    main()
