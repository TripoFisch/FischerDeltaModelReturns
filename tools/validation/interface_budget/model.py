"""Read-only represented-water inventories and signed flux diagnostics."""
from __future__ import annotations

import numpy as np


def wet_integrals(x, y, triangles, depth, scalar):
    """Exact P1 depth and P1*P1 scalar integrals over h>0 within each triangle.

    Returns per-triangle water volume and scalar-volume proxy. No unit density
    or specific-heat assumption turns these proxies into salt mass or heat.
    """
    xy = np.column_stack((x, y)).astype(float)
    tri = np.asarray(triangles, dtype=int)
    h, c = np.asarray(depth, float), np.asarray(scalar, float)
    if not np.isfinite(xy).all() or not np.isfinite(h).all() or not np.isfinite(c).all():
        raise ValueError("Nonfinite geometry or field; no selective inventory mask")
    pts, ht, ct = xy[tri], h[tri], c[tri]
    area = abs((pts[:, 1, 0]-pts[:, 0, 0])*(pts[:, 2, 1]-pts[:, 0, 1])
               -(pts[:, 2, 0]-pts[:, 0, 0])*(pts[:, 1, 1]-pts[:, 0, 1]))/2
    if np.any(area <= 0):
        raise ValueError("Degenerate triangle")
    volume, inventory = np.zeros(len(tri)), np.zeros(len(tri))
    whole = (ht >= 0).all(axis=1)
    volume[whole] = area[whole]*ht[whole].sum(axis=1)/3
    inventory[whole] = area[whole]*(ht[whole].sum(axis=1)*ct[whole].sum(axis=1)
                                   +(ht[whole]*ct[whole]).sum(axis=1))/12
    partial = np.flatnonzero((ht > 0).any(axis=1) & ~whole)
    for i in partial:
        polygon = [np.r_[pts[i,j], ht[i,j], ct[i,j]] for j in range(3)]
        clipped = []
        for j, a in enumerate(polygon):
            b = polygon[(j+1)%3]
            if a[2] >= 0:
                clipped.append(a)
            if (a[2] > 0 and b[2] < 0) or (a[2] < 0 and b[2] > 0):
                clipped.append(a+(b-a)*(a[2]/(a[2]-b[2])))
        for j in range(1,len(clipped)-1):
            p = np.array([clipped[0],clipped[j],clipped[j+1]])
            ar = abs((p[1,0]-p[0,0])*(p[2,1]-p[0,1])
                     -(p[2,0]-p[0,0])*(p[1,1]-p[0,1]))/2
            volume[i] += ar*p[:,2].sum()/3
            inventory[i] += ar*(p[:,2].sum()*p[:,3].sum()+np.dot(p[:,2],p[:,3]))/12
    return volume, inventory


def signed_integrals(times, flux, max_gap=3600):
    """Integrate piecewise-linear flux, splitting every sign reversal.

    Invalid endpoints and gaps remove the whole interval; no interpolation
    across missing data. Positive is outward, negative inward. Columns may
    be separate edges; they are split before summation to retain counterflow.
    """
    t, f = np.asarray(times,float), np.asarray(flux,float)
    if f.ndim == 1:
        f = f[:,None]
    if len(t) != len(f) or np.any(np.diff(t) <= 0):
        raise ValueError("Increasing paired times required")
    dt = np.diff(t)
    valid = (dt <= max_gap) & np.isfinite(f[:-1]).all(axis=1) & np.isfinite(f[1:]).all(axis=1)
    a, b, h = f[:-1][valid], f[1:][valid], dt[valid,None]
    pos = h*(np.maximum(a,0)+np.maximum(b,0))/2
    neg = h*(np.maximum(-a,0)+np.maximum(-b,0))/2
    reversal = a*b < 0
    crossing = np.divide(abs(a),abs(a)+abs(b),out=np.zeros_like(a),where=reversal)
    pos = np.where(reversal, np.where(a>0,h*crossing*a/2,h*(1-crossing)*b/2),pos)
    neg = np.where(reversal, np.where(a<0,-h*crossing*a/2,-h*(1-crossing)*b/2),neg)
    outward, inward = float(pos.sum()), float(neg.sum())
    return {"outward": outward, "inward": inward, "net_outward": outward-inward,
            "covered_seconds": float(dt[valid].sum()), "intervals": int(valid.sum()),
            "excluded_intervals": int((~valid).sum())}


def vector_scores(observed, model):
    o,m=np.asarray(observed,complex),np.asarray(model,complex)
    if o.shape!=m.shape or not np.isfinite(o).all() or not np.isfinite(m).all():
        raise ValueError("Supply the explicit common finite vector mask")
    if not len(o):
        return {"pairs":0}
    scale=np.sqrt(np.mean(abs(o)**2)*np.mean(abs(m)**2))
    rho=np.mean(np.conj(o)*m)/scale if scale>0 else complex(np.nan,np.nan)
    direction=(abs(o)>=0.1)&(abs(m)>0)
    return {"pairs":len(o),"vector_rmse_m_s":float(np.sqrt(np.mean(abs(m-o)**2))),
            "east_bias_m_s":float((m-o).real.mean()),"north_bias_m_s":float((m-o).imag.mean()),
            "speed_mae_m_s":float(np.mean(abs(abs(m)-abs(o)))),
            "complex_correlation":float(abs(rho)) if np.isfinite(rho) else None,
            "veering_degrees":float(np.degrees(np.angle(rho))) if np.isfinite(rho) else None,
            "direction_pairs":int(direction.sum()),
            "direction_mae_degrees":float(np.mean(abs(np.degrees(np.angle(m[direction]/o[direction]))))) if direction.any() else None}
