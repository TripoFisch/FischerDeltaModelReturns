"""Synthetic two-phase decoder check, separate from original observations."""
from datetime import datetime,timezone
import gzip
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import GRID, SITES, HERE, sample, metrics, load


def main(meta, forecasts):
    rows, _ = load(forecasts)
    expected = json.loads((HERE.parent/"bay_current_layers_20261231/flowpack.json").read_bytes())
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for site in SITES:
            m = expected[site]
            (folder/(site+".json")).write_bytes((meta/(site+".json")).read_bytes())
            data = []
            for i,t in enumerate(GRID):
                for delta in ((-180,180) if i%2 else (0,)):
                    utc = datetime.fromtimestamp(t+delta,timezone.utc).strftime("%Y-%m-%d %H:%M")
                    data.append(dict(t=utc, b=m["realtime"], s=10.+i, d=90.))
            body = dict(metadata=dict(id=site),data=data)
            (folder/(site+"_fixture.json.gz")).write_bytes(gzip.compress(json.dumps(body).encode()))
            values, _ = sample(folder,site,m,GRID[-1]+180)
            np.testing.assert_allclose(values[:,0],np.arange(len(GRID))+10.)
            subset = [r for r in rows if r["site"]==site]
            assert metrics(subset,values)["complete"]
            partial, _ = sample(folder,site,m,GRID[15])
            assert metrics(subset,partial)["n"]==15
            assert not metrics(subset,partial)["complete"]
    print("Both interleaved clock sets and early receipt cutoff verified on four instruments.")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
