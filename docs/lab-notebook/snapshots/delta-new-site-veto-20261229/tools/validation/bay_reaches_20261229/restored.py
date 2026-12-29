"""Enumerate the existing November arms separately from future experiments."""

import numpy as np, pandas as pd, json
from new_stations import supplement, HERE
from contextlib import redirect_stdout
from io import StringIO
import hashlib

names = "availability avgchannel benchlocal benchtogether bias carry cellreach corepair curvelocal curvetogether cutoff datarate dynamic eccarry eccurves ecmeter ecwaves ecweights eqinverse existingtract gentlelocal gentletogether island leaststress levee leveemin linkpaired linkwater marginlocal margintogether moment near neutralized observedsite openness opennessmin priorflow reachstate recovery redynamic reedbed reedcore reloop removetide renear sensorstress shelves shelvesmin shoreline shortstress slowzone slowzonemin softsalt sourced sourcedmin strength surestress tracking transpose viastress watercontact westmud westport westportmin".split()
tags = {}
source = []
for label in names:
    path = HERE / (label + "-review.json")
    raw = path.read_bytes()
    info = json.loads(raw)
    for key, test in info["arms"].items():
        ok = key != "tract" and label != "existingtract"
        primary = info["control"] == "prior"
        source.append(
            dict(
                study=label,
                tag=key,
                control=info["control"],
                november=ok,
                eligible=test.get("eligible_for_followup"),
                sha256=hashlib.sha256(raw).hexdigest(),
            )
        )
        if not ok:
            continue
        if key not in tags or primary:
            tags[key] = (label, test, primary)
pd.DataFrame(source).to_csv(HERE / "restored-list.csv", index=False)
with redirect_stdout(StringIO()):
    supplement("restored-list", sorted(tags))
f = pd.read_csv(HERE / "restored-list-extended.csv")
rows = []
for (kind, m), q in f.groupby(["agency", "new"]):
    for k, (lb, test, primary) in tags.items():
        whole = q[q.band == "whole"]
        pct = 100 * (q[k] / q.prior - 1.0)
        j = pct.idxmax()
        average = 100 * (whole[k] / whole.prior - 1.0).mean()
        rows.append(
            dict(
                agency=kind,
                recovered=m,
                arm=k,
                group=lb,
                original=primary,
                preliminary=test.get("eligible_for_followup"),
                sites=len(whole),
                n=len(q),
                prior=whole.prior.mean(),
                candidate=whole[k].mean(),
                relative=average,
                losses=int((pct > 5).sum()),
                max_error=pct.max(),
                worst=q.loc[j, "site"],
                band=q.loc[j, "band"],
                increases=whole[k].mean() > whole.prior.mean() + 1e-10,
                clear=average <= 1e-10 and pct.max() <= 5,
            )
        )
a = pd.DataFrame(rows)
a.to_csv(HERE / "restored-outcome.csv", index=False)
for (d, n), p in a.groupby(["agency", "recovered"]):
    x = p[p.preliminary & p.original]
    print(
        d,
        n,
        len(p),
        p.sites.max(),
        len(x),
        p.clear.sum(),
        p.increases.sum(),
        (p.losses > 0).sum(),
        x.clear.sum(),
        x.increases.sum(),
        (x.losses > 0).sum(),
    )
    if n:
        print(x.loc[~x.clear, "arm"].tolist()[:30])
