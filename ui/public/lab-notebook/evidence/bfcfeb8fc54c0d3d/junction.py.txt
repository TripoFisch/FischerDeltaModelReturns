"""Junction 398. Hydraulic continuity and advected EC proxies at 15-minute spacing."""
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def stats(v):
    v = v[np.isfinite(v)]
    return dict(n=len(v), mean=float(v.mean()), rms=float(np.mean(v*v)**0.5),
                peak=float(np.max(np.abs(v))))


def against(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    return dict(**stats(x[ok]-y[ok]), corr=float(np.corrcoef(x[ok],y[ok])[0,1]))


def analyze(d):
    t = d["time"]
    assert np.all(np.diff(t) == 900)
    interval = np.diff(t)
    q = (d["in489"] + d["out489"]) / 2
    out = {
        "rows": len(t),
        "signed": against(q, d["discharge"]),
        "opposite": against(-q, d["discharge"]),
        "ec": against(d["ec489"], d["specific_conductance"]),
        "channels": {},
    }
    for i in ("488", "489", "490"):
        inflow = d["in"+i] - d["out"+i]
        actual = np.diff(d["v"+i]) / interval
        mid = (inflow[:-1] + inflow[1:]) / 2
        out["channels"][i] = {
            "volume_rate": stats(actual),
            "trapezoid_error": against(mid, actual),
            "reversed_error": against(-mid, actual),
            "end_error": against(inflow[1:], actual),
            "net_volume_error_m3": float((mid - actual) @ interval),
        }
    # Positive values supply the node. Include local drain and withdrawal.
    q398 = np.column_stack([d["out488"], d["out489"], -d["in490"],
                            d["dicu_drain_398"], d["dicu_div_398"]])
    conc = np.column_stack([d["ec488"], d["ec489"], d["ec490"],
                            d["conc_dicu_drain_398"], d["conc_dicu_div_398"]])
    assert (q398[:, 4] <= 0).all() and np.isfinite(conc).all()
    out["residual"] = stats(q398.sum(axis=1))
    out["residual_without_laterals"] = stats(q398[:,:3].sum(axis=1))
    weights = np.full(len(t), 900.)
    weights[[0,-1]] *= 0.5
    supply = np.maximum(q398, 0.)
    total = supply.sum(axis=1)
    assert np.all(total > 0.)
    mix = (supply*conc).sum(axis=1)/total
    out["donors"] = ["488","489","490","drain","diversion"]
    for name, sign in (("toward398",1), ("toward373",-1)):
        valid = q398[:,1]*sign > 0
        w = weights*valid
        inflows = w @ supply
        loads = w @ (supply*conc)
        # Diagnostic perfectly mixed draw at the junction. This is the whole
        # channel concentration, not the transport solver's end-face state.
        discharge = w * np.abs(q398[:,1])
        receiver = discharge @ (supply/total[:,None])
        out[name] = {
            "rows": int(valid.sum()),
            "volume_m3": inflows.tolist(), "ec_volume": loads.tolist(),
            "inlet_mean_ec": float(loads.sum()/inflows.sum()),
            "489_volume_m3": float(discharge.sum()),
            "489_draw_by_source_m3": receiver.tolist() if sign < 0 else None,
            "489_draw_ec": float(discharge @ mix / discharge.sum()) if sign < 0 else None,
            "489_cell_ec": float(discharge @ d["ec489"] / discharge.sum()),
        }
    return out


def evaluate():
    result = {"sha256":{}}
    for name in ("dec02","dec20"):
        with np.load(HERE/(name+".npz"),allow_pickle=False) as a:
            result[name] = analyze({k:a[k].astype(float) for k in a.files})
    for name in ("dec02.npz","dec20.npz","extract.json","junction.py"):
        result["sha256"][name] = hashlib.sha256((HERE/name).read_bytes()).hexdigest()
    return result


if __name__ == "__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
