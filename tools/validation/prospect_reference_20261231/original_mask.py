"""Repeat the original 7-site screens, separate from the later common current screen."""
from pathlib import Path
import json
import sys
import tempfile

import numpy as np
import fork_grade
from fork_pool import pooled
from gate_check import write
from common_water import DATES, digest, SITES, ROOT


def repeat(lab, source):
    frozen = json.loads((ROOT/"delta_shear_transfer_20261230"/"pooled.json").read_bytes())
    opening = json.loads((ROOT/"prospect_taper_20261231"/"receipt.json").read_bytes())
    charts = json.loads((source/"receipt.json").read_bytes())
    with tempfile.TemporaryDirectory(dir=source) as work:
        tmp = Path(work)
        for day,label in DATES.items():
            original = lab/"forks"/(label+".npz")
            revised = source/(day+".npz")
            assert digest(original) == opening["cases"][label]["source"]
            assert digest(revised) == charts[day]["predictions"]
            with np.load(original,allow_pickle=False) as p, np.load(revised,allow_pickle=False) as r:
                data = {k:p[k] for k in ("base","dsm","shear","earlier","t")}
                np.testing.assert_array_equal(data["t"],r["t"])
                np.testing.assert_array_equal(data["dsm"],r["legacy"][:,:len(SITES)])
                data.update(same=r["dsm"][:,:len(SITES)],weighted=r["weighted"][:,:len(SITES)])
            (tmp/(label+".json")).write_text("{}")
            np.savez(tmp/(label+".npz"),**data)
        current = pooled(fork_grade.run(tmp,extra=("same","weighted")))
    rows = []
    for k,sites in current.items():
        for station,periods in sites.items():
            for scope in ("supported","all"):
                for period,group in periods[scope].items():
                    old = frozen[k][station][scope][period]
                    assert old["n"] == group["n"]
                    if not old["n"]:
                        continue
                    for m,v in old["methods"].items():
                        assert v == group["methods"][m]
                    for m,v in group["methods"].items():
                        rows.append(dict(field=k,station=station,scope=scope,period=period,
                                         method=m,n=group["n"],**v))
    write(source/"original_mask.csv",rows)


if __name__ == "__main__":
    repeat(*(Path(s) for s in sys.argv[1:]))
