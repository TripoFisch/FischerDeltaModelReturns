"""Gate forcing, local gauges and support. No solver output is used here."""
from dataclasses import asdict
from datetime import datetime
import csv
import json
import re
import hashlib
import numpy as np
import h5py
from fdmr_plugins.dsm2 import operate
from marsh import (CASES, HERE, MC, TR, LOG, DIGEST, GATE, PST, RADIAL,
                   package, clock, log_states, records, save, sha, utc)


def series_digest(x):
    return hashlib.sha256(x.astype("<f8").tobytes()).hexdigest()


def topology(c, t):
    pkg = package(c)
    folder = "run" if c != "nov19" else "20261119T1200Z-asof"
    tf = pkg / folder / "output/hist_fc_mss.h5"
    target = [434, 435, 436, 511, 512, 513, 517, 528]
    with h5py.File(tf) as f:
        a = f["hydro/input/channel"][:]
        ch = {str(x["chan_no"]): {k: int(x[k]) for k in ("upnode", "downnode", "length")}
              for x in a if x["chan_no"] in target}
    tb = operate.tables(tf)
    [g] = [q for q in tb.gates if q.name == GATE]
    assert int(g.obj) == 512 and g.node == 418
    s = {r[0]: r for r in tb.series if r[0].startswith(("mscs_", "mtzsl_"))}
    assert len(s) == 6
    paths = {r[2] for r in s.values()}
    assert len(paths) == 1
    desc = dict(channels_ft=ch, structure_ft=asdict(g), radial_expressions=[
        e for e in tb.expressions if e[0].startswith("mscs_")],
        rules=[r for r in tb.rules if r[0].startswith("mscs_")],
        input_dss_sha256=sha(paths.pop()), series={k: v[3] for k,v in s.items()})
    x = {k: operate.series_on_steps(v, t, pkg / "runtime/dsstool") for k,v in s.items()}
    return desc, x


def changes(t, x):
    y = np.column_stack(list(x.values()))
    ii = np.flatnonzero(np.r_[True, (np.diff(y, axis=0) != 0).any(axis=1)])
    return dict(keys=list(x), settings=[[utc(t[i]), *y[i].tolist()] for i in ii])


def compare(c, t, x, clock_name):
    mode, n = log_states(t, clock_name)
    code, forward, reverse = [x[k] for k in RADIAL]
    log_max = n / 3
    row = {
        "steps": len(t),
        "modes_different_steps": int((code != mode).sum()),
        "all_radial_shut_steps": int((code == 0).sum()),
        "tidal_log_steps": int((mode < 0).sum()),
        "tidal_input_steps": int((code < 0).sum()),
        "logged_one_gate_offline_steps": int((n == 2).sum()),
        "nominal_count_mismatch_steps": int((abs(forward - log_max) > 0.001).sum()),
        "two_thirds_effective_steps": int((abs(forward - 0.667) <= 0.001).sum()),
    }
    assert np.isin(code, [-10, 0, 1]).all()
    assert np.all(reverse[code != 1] == 0)
    assert np.all(reverse[code == 1] == forward[code == 1])
    return row


# CDEC metadata call is contemporaneous with the research run. The station
# header cannot prove which side of the structure the intake samples.
def metadata():
    out = {}
    for site in ("MSL","NSL","BDL","CSE"):
        p = MC / (site + ".html")
        text = re.sub(r"<[^>]*>", "", p.read_text(errors="replace"))
        lat, lon = re.search(r"Latitude([\d.]+)&#176Longitude(-?[\d.]+)", text).groups()
        out[site] = dict(url="https://cdec.water.ca.gov/dynamicapp/staMeta?station_id="+site,
                         sha256=sha(p), latitude=float(lat), longitude=float(lon))
    return out


def csv_data(c, t):
    out = {}
    a = {}
    for site, sensors in (("NSL",(20,21,1)),("MSL",(1,)),("CSE",(1,))):
        p = MC / (utc(t[0])[5:10].replace("-","") + "-" + site + ".csv")
        a[p.name] = dict(sha256=sha(p), support={})
        with p.open(newline="") as f:
            rows = list(csv.DictReader(f))
        for k in sensors:
            value = np.full(len(t), np.nan)
            n = dict(dupes=0, flagged=0, invalid=0, other_clock=0)
            seen = set()
            for r in rows:
                assert r["DURATION"] == "E" and r["STATION_ID"] == site
                if int(r["SENSOR_NUMBER"]) != k:
                    continue
                assert r["UNITS"].strip() == {1:"FEET",20:"CFS",21:"FT/SEC"}[k]
                stamp = int(datetime.strptime(r["DATE TIME"],"%Y%m%d %H%M").replace(tzinfo=PST).timestamp())
                j, rem = divmod(stamp - t[0], 900)
                if rem or j < 0 or j >= len(t) or r["DATE TIME"] != r["OBS DATE"]:
                    n["other_clock"] += 1
                    continue
                if j in seen:
                    n["dupes"] += 1
                    value[j] = np.nan
                    continue
                seen.add(j)
                if r["DATA_FLAG"].strip():
                    n["flagged"] += 1
                    continue
                try:
                    v = float(r["VALUE"])
                except ValueError:
                    v = np.nan
                if not abs(v) < (100000 if k == 20 else 20):
                    n["invalid"] += 1
                    continue
                value[j] = v
            n.update(possible=len(t), supported=int(np.isfinite(value).sum()))
            a[p.name]["support"][str(k)] = n
            out[site + str(k)] = value
    np.savez_compressed(MC / (c + "-cdec.npz"), t=t, **out)
    return a, out


def sign(c, t, obs):
    q, v = obs["NSL20"], obs["NSL21"]
    h = obs["MSL1"] - obs["NSL1"]
    # Differentiate only supported adjacent records and exclude edges.
    dq = np.roll(q, -1) - np.roll(q, 1)
    dq[[0,-1]] = np.nan
    start = t[0] if c == "oct03" else int(datetime(2026, 9, 9, tzinfo=PST).timestamp())
    keep = (t > start) & np.isfinite(h + q + dq)
    nz = keep & np.isfinite(v) & (v != 0) & (q != 0)
    if keep.sum() < 500 or nz.sum() < 500:
        return dict(n=keep.sum(), nonzero=nz.sum(), direction=0)
    co = np.corrcoef([h[keep], q[keep], dq[keep]])[0, 1:]
    s = np.sign(co[np.argmax(abs(co))])
    agree = np.mean(np.sign(v[nz]) == np.sign(q[nz]))
    ok = (abs(co).max() > 0.4 and (co*s).min() > -0.3 and agree >= 0.95)
    return dict(n=keep.sum(), nonzero=nz.sum(), agreement=agree, pressure_q=co[0],
                pressure_accel=co[1], direction=int(s) if ok else 0)


def main():
    save("dwr.json", dict(source=LOG, sha256=DIGEST, rows=records()))
    data = dict(gauges=metadata(), cases={}, packages={})
    signatures = {}
    for c in CASES:
        i, j = clock(c)
        t = np.arange(i + 300, j + 1, 300)
        locs = json.loads((TR / (c + "-flags.json")).read_bytes())
        support = {r["site"]:[s, r["channel"], r["x"]] for s, r in locs.items()
                   if r["site"] in ("MSL","NSL","HUN","BDL","CSE","SSI","CLL")}
        desc, x = topology(c, t)
        assert data["packages"].setdefault(package(c).name, desc) == desc
        t15 = np.arange(i, j + 1, 900)
        csvs, obs = csv_data(c, t15)
        if c in ("oct03", "sep03"):
            signatures[c] = sign(c, t15, obs)
        row = data["cases"][c] = dict(start=utc(i), end=utc(j), station_positions_m=support,
            raw_csv=csvs, controls=changes(t,x), inputs_sha256={k:series_digest(v) for k,v in x.items()})
        for zone in ("PST","Pacific"):
            row[zone] = compare(c,t,x,zone)
        print(c, row["PST"], flush=True)
    save("audit.json", data)
    print(signatures)
    save("sign.json", signatures)


if __name__ == "__main__":
    main()
