"""Frozen four-hour development test of exact cell/edge transport constraints."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import lsmr


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def triangle_geometry(xy, tri):
    d1, d2 = xy[tri[:, 1]]-xy[tri[:, 0]], xy[tri[:, 2]]-xy[tri[:, 0]]
    area = abs(d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0])/2
    grad = np.linalg.inv(np.concatenate([np.ones((len(tri), 3, 1)), xy[tri]], axis=2))[:, 1:, :]
    return area, grad


def boundary(xy, tri):
    neighbours = {}
    for a, b, c in tri:
        for x, y, z in [(a, b, c), (b, c, a), (c, a, b)]:
            neighbours.setdefault(tuple(sorted((x, y))), []).append(z)
    edges = np.asarray([e for e, others in neighbours.items() if len(others) == 1])
    delta = xy[edges[:, 1]]-xy[edges[:, 0]]
    normals = np.c_[delta[:, 1], -delta[:, 0]]
    third = np.asarray([neighbours[tuple(e)][0] for e in edges])
    normals[np.einsum('ij,ij->i', normals, xy[third]-xy[edges[:, 0]]) > 0] *= -1
    return edges, normals


def edge_matrix(xy, tri, h, selected):
    edges, normal = boundary(xy, tri)
    lookup = {tuple(e): i for i, e in enumerate(edges)}
    selected = np.sort(np.asarray(selected, int), axis=1)
    normal = normal[[lookup[tuple(e)] for e in selected]]
    a, b = selected.T
    weight = np.c_[2*h[a]+h[b], h[a]+2*h[b]]/6
    cols = np.c_[a, b, a+len(h), b+len(h)]
    vals = np.c_[weight*normal[:, :1], weight*normal[:, 1:]]
    return sparse.coo_matrix((vals.ravel(), (np.repeat(np.arange(len(a)), 4), cols.ravel())),
                             shape=(len(a), 2*len(h))).tocsr()


def cell_matrix(xy, tri, h):
    area, grad = triangle_geometry(xy, tri)
    dh = np.einsum('tji,ti->tj', grad, h[tri])
    coeff = area[:, None, None]*(h[tri].mean(axis=1)[:, None, None]*grad+dh[:, :, None]/3)
    cols = np.concatenate([tri, tri+len(h)], axis=1)
    values = coeff.reshape(len(tri), 6)
    matrix = sparse.coo_matrix((values.ravel(), (np.repeat(np.arange(len(tri)), 6), cols.ravel())),
                               shape=(len(tri), 2*len(h))).tocsr()
    mass = np.bincount(tri.ravel(), weights=np.repeat(area*h[tri].mean(axis=1)/3, 3), minlength=len(h))
    return matrix, mass, area, grad


def stats(v):
    return dict(max_abs=float(abs(v).max()), rms=float(np.sqrt(np.mean(v*v))))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('root', type=Path); ap.add_argument('out', type=Path)
    args = ap.parse_args(); args.out.mkdir(parents=True, exist_ok=False)
    plan_path = Path(__file__).with_name('plan.json'); plan = json.loads(plan_path.read_text())
    folder = args.root/'results/fields-h2'; series_path = folder/'series.npz'
    assert sha(series_path) == plan['input_series_sha256']
    cg_path = folder/'branches/control/geometry/coast.json'; bg_path = folder/'branches/control/geometry/bay.json'
    cg, bg = json.loads(cg_path.read_text()), json.loads(bg_path.read_text())
    xy, tri = np.c_[cg['x'], cg['y']], np.asarray(cg['triangles'], int)
    bxy, btri = np.c_[bg['x'], bg['y']], np.asarray(bg['triangles'], int)
    join = np.asarray(cg['edges']['bay'], int); bjoin = np.asarray(bg['edges']['coast'], int)
    key = lambda coords, edge: tuple(sorted(tuple(coords[n]) for n in edge))
    mapped = {key(bxy, e): i for i, e in enumerate(bjoin)}
    assert len(mapped) == len(join) == len(bjoin)
    order = [mapped[key(xy, e)] for e in join]
    edges, _ = boundary(xy, tri)
    water = {tuple(sorted(e)) for e in [*join, *cg['edges']['open']]}
    shore = np.asarray([e for e in edges if tuple(e) not in water])
    held = {}; rows = []
    with np.load(series_path) as source:
        used = source['bay_used']; times = source['t']
        values = {k:source[k][plan['hours_indices']] for k in ['coast_control_u','coast_control_v','coast_control_level',
                                                            'bay_control_u','bay_control_v','bay_control_level']}
    for j, index in enumerate(plan['hours_indices']):
        started = time.monotonic()
        h = np.asarray(cg['depth_m'])+values['coast_control_level'][j].astype(float)
        bh = np.asarray(bg['depth_m'])+values['bay_control_level'][j, used].astype(float)
        assert h.min()>0 and bh.min()>0
        base = np.concatenate([values['coast_control_u'][j], values['coast_control_v'][j]]).astype(float)
        donor = np.concatenate([values['bay_control_u'][j, used], values['bay_control_v'][j, used]]).astype(float)
        cells, mass, area, grad = cell_matrix(xy, tri, h)
        coast_edge = edge_matrix(xy, tri, h, join)
        land_edge = edge_matrix(xy, tri, h, shore)
        target = -(edge_matrix(bxy, btri, bh, bjoin)@donor)[order]
        rhs = np.r_[np.zeros(len(tri)), target-coast_edge@base, np.zeros(len(shore))]
        matrix = sparse.vstack([cells, coast_edge, land_edge], format='csr')
        invroot = 1/np.sqrt(np.r_[mass, mass])
        whitened = matrix.multiply(invroot[None, :]).tocsr()
        scale = 1/np.sqrt(np.asarray(whitened.power(2).sum(axis=1)).ravel())
        normed = whitened.multiply(scale[:, None]).tocsr()
        settings = plan['solver']
        sol = lsmr(normed, rhs*scale, atol=settings['atol'], btol=settings['btol'],
                   conlim=settings['conlim'], maxiter=settings['maxiter'])
        correction = invroot*sol[0]
        corrected = base+correction
        rounded = corrected.astype(np.float32).astype(float)
        metrics = {}
        for name, value in [('float64', corrected), ('float32', rounded)]:
            du = value-base; residual = matrix@du-rhs
            speed = np.hypot(value[:len(h)], value[len(h):])
            base_speed = np.hypot(base[:len(h)], base[len(h):])
            g = np.einsum('tji,cti->tcj', grad, value.reshape(2, -1)[:, tri])
            bgrad = np.einsum('tji,cti->tcj', grad, base.reshape(2, -1)[:, tri])
            metrics[name] = dict(cell_added_transport_m3s=stats(residual[:len(tri)]),
                join_target_miss_m3s=stats(residual[len(tri):len(tri)+len(join)]),
                shore_added_transport_m3s=stats(residual[-len(shore):]), max_constraint_error_m3s=float(abs(residual).max()),
                maximum_speed_mps=float(speed.max()), max_speed_ratio=float(speed.max()/base_speed.max()),
                maximum_gradient_per_s=float(np.linalg.norm(g, axis=(1,2)).max()),
                max_gradient_ratio=float(np.linalg.norm(g, axis=(1,2)).max()/np.linalg.norm(bgrad, axis=(1,2)).max()),
                increment_mps=stats(np.hypot(du[:len(h)], du[len(h):])),
                mass_weighted_increment_norm=float(np.sqrt(np.sum(np.r_[mass,mass]*du*du))),
                global_added_boundary_m3s=float(np.sum(edge_matrix(xy,tri,h,edges)@du)),
                area_weighted_added_divergence_Hu_mps=float(np.sqrt(np.sum((cells@du)**2/area)/area.sum())))
        metrics['gates'] = dict(float64=metrics['float64']['max_constraint_error_m3s']<=.01,
                                float32=metrics['float32']['max_constraint_error_m3s']<=.01,
                                speed=metrics['float32']['max_speed_ratio']<=2,
                                gradient=metrics['float32']['max_gradient_ratio']<=2)
        row = dict(index=index,time=int(times[index]),wall_s=time.monotonic()-started,
                   unknowns=matrix.shape[1],rows=matrix.shape[0],nnz=matrix.nnz,
                   lsmr_stop=int(sol[1]),iterations=int(sol[2]),normr=float(sol[3]),normar=float(sol[4]),
                   normA=float(sol[5]),condition_estimate=float(sol[6]),normx=float(sol[7]),metrics=metrics)
        rows.append(row)
        held[f'float64_{index}']=corrected;held[f'float32_{index}']=rounded.astype(np.float32)
        (args.out/f'hour-{index}.json').write_text(json.dumps(row,indent=2,allow_nan=False)+'\n')
        print(json.dumps(row,allow_nan=False),flush=True)
    np.savez_compressed(args.out/'solutions.npz',**held)
    receipt=dict(created_utc=dt.datetime.now(dt.timezone.utc).isoformat(),complete=True,
                 all_fixed_checks_pass=all(all(r['metrics']['gates'].values()) for r in rows),hours=rows,
                 sources={str(p):sha(p) for p in [Path(__file__),plan_path,series_path,cg_path,bg_path,args.out/'solutions.npz']},
                 scope=plan['support'],decision='Development feasibility only; no production promotion or full replay authorized by this output.')
    (args.out/'receipt.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main()
