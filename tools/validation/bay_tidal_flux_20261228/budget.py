"""Separate selective export, incoming contrasts and closure without mixing time scales."""
import sys
import numpy as np
from score import HERE, pairs, write


def terms(rates, c0, v1):
    vi, vo, mi, mo = rates
    inc = (mi - c0*vi) / v1
    out = (c0*vo - mo) / v1
    return dict(in_m3=float(vi), out_m3=float(vo), in_tracer=float(mi), out_tracer=float(mo),
                in_ec=float(mi/vi) if vi else None, out_ec=float(mo/vo) if vo else None,
                inward=float(inc), export=float(out), net=float(inc+out))


def change(start, end, rates):
    v0, m0 = start
    v1, m1 = end
    c0, c1 = m0/v0, m1/v1
    vi, vo, mi, mo = rates
    dv = (v1-v0)-(vi-vo)
    dm = (m1-m0)-(mi-mo)
    water = dv / max(v0,v1,vi,vo,1)
    tracer = dm / max(m0,m1,mi,mo,1)
    total = terms(rates, c0, v1)
    closure = (dm-c0*dv) / v1
    assert abs(total['net']+closure-(c1-c0)) < 1.e-8
    return dict(c0=float(c0), c1=float(c1), delta=float(c1-c0), closure=float(closure),
                residual_m3=float(dv), residual_ec_m3=float(dm), relative_water=float(water),
                relative_tracer=float(tracer), flagged=bool(max(abs(tracer),abs(water)) > 1.e-6),
                **total)


def block(f, j, ids, first, stop, river):
    nodes = f['ports'][:,1]
    within = np.isin(f['ports'][:,0], ids)
    outside = np.isin(nodes, f['outside'])
    before, after = f['inventory'][[first,stop],j,:]
    rates = f['flux'][first:stop].sum(0)
    total = change(before, after, rates[within].sum(0))
    c0, v1 = total['c0'], after[0]
    open_nodes = {}
    for node in sorted(set(nodes[within & outside])):
        port = rates[within & (nodes == node)].sum(0)
        a = terms(port, c0, v1)
        if river and node in (72, 97):
            # Shares of mixed inflows, including any non-channel supply as the remainder.
            mix = {}
            residue = port[[0,2]].copy()
            for (ch, n), share in zip(f['donors'], f['supply'][first:stop].sum(0)):
                if node == n:
                    residue -= share
                    mix[str(ch)] = terms([share[0],0.,share[1],0.],c0,v1)
            assert all(residue >= -1.e-8 * np.maximum(port[[0,2]], 1.)), residue
            mix['other_or_roundoff'] = terms([residue[0],0.,residue[1],0.],c0,v1)
            a['supply'] = mix
        open_nodes[str(node)] = a
    interior = terms(rates[within & ~outside].sum(0), c0, v1)
    assert abs(total['net']-sum(x['net'] for x in open_nodes.values())-interior['net']) < 1.e-8
    return dict(seconds=int(f['seconds'][first:stop].sum()), total=total, interior=interior,
                at_node=open_nodes)


def audit():
    result = {}
    for area in ('river', 'marsh'):
        for warm, runs, f in pairs(area):
            case = warm['case']
            t = f['seconds']
            complete = int((t == 90000).sum())
            assert complete == 13 and len(t) == complete+1
            assert all(t[:-1] == 90000) and 0 < t[-1] < 90000
            assert t.sum() == warm['end'] - warm['origin']
            for j, (name, ids) in enumerate(runs['control']['targets'].items()):
                key = case+' '+name
                ranges = dict(first=(0,1), later=(1,complete), complete=(0,complete),
                              tail=(complete,complete+1), window=(0,len(t)))
                ranges.update({f'block{i+1}':(i,i+1) for i in range(1,complete)})
                rows = {label:block(f,j,ids,start,stop,area=='river')
                        for label,(start,stop) in ranges.items()}
                result[key] = dict(updated=runs['control']['supported'], sections=rows)
                print(key, 'flags', [label for label,r in rows.items() if r['total']['flagged']])
                for k in ('first','later','window'):
                    row = rows[k]
                    print(k, *[round(row['total'][x],2) for x in ('c0','delta','inward','export','closure')],
                          'junctions', {n:round(x['net'],2) for n,x in row['at_node'].items()},
                          'interior', round(row['interior']['net'],3))
    return result


if __name__ == '__main__':
    write(HERE/'budgets.json', audit(), '--check' in sys.argv)

