"""Conservative virtual sections on the two original slough channels."""
from pathlib import Path
import csv
import json

import numpy as np

from branch_projection import CHANNELS
from control import ARCHIVE,CASES,digest as digest,origin
from fdmr_plugins.dsm2 import network
from store_capture import section,geometry

HERE = Path(__file__).resolve().parent
SURVEY = HERE.parent/"steamboat_mapping_20261231"
CLOCK = HERE.parent/"endpoint_clock_20261231"
SCHEMES = ("original","grid","distributed","equivalent")
QUERY = (0.5,1.,1.5,2.,2.5)
REFERENCE = 1.5
ARMS = {"SUT":(339,300,[378,379,380,418,419]),"SSS":(340,303,[383,384,419,420])}
REFINE = {"SUT":6,"SSS":9}
KNOTS = {"SUT":1,"SSS":2}


def read(path):
    return json.loads(path.read_bytes())


def table(file):
    with file.open() as f:
        return list(csv.DictReader(f))


def fixed(base):
    tf = base/ARCHIVE
    clock = np.arange(6049)*300+CASES["10-18"]["last"]-6048*300
    return network.read(tf,origin(tf,clock),2)[0]


def topology(net,s):
    info = read(SURVEY/"evidence.json")
    record = info["catalog"][s]
    arm = read(CLOCK/"receipt.json")["layout"][s]
    assert info["datum"]["grid"]==record["vertical"]=="NAVD88"
    assert arm["channel"]==CHANNELS[s] and arm["index"]==net.channel_ids.index(CHANNELS[s])
    u,v,length,n,shape = net.channels[arm["index"]]
    assert len(shape)==1+KNOTS[s] and abs(arm["length_ft"]*.3048-length)<.01
    assert length==record["model_m"] and n==record["roughness"]
    neighbors = sorted(net.channel_ids[i] for i,(a,b,*_) in enumerate(net.channels) if {a,b}&{u,v})
    assert (net.node_ids[u],net.node_ids[v],neighbors)==ARMS[s]
    points = [r for r in table(SURVEY/"coordinates.csv") if r["code"]==s]
    assert all(int(r["channel"])==CHANNELS[s] for r in points)
    assert len(points)==3 and {r["agency"] for r in points}=={"USBR","CDEC","USGS"}
    return dict(up=net.node_ids[u],down=net.node_ids[v],adjacent=neighbors,roughness=n,
                length=length,plan_length=record["line_m"],original_intervals=KNOTS[s],
                target_intervals=KNOTS[s]*REFINE[s],legacy_vertical=record["vertical"],
                current_vertical=record["state_datum"],geometry=geometry(net),
                orientation="from upstream",candidates=points)


def quadrature(count):
    assert count>=3 and count%2==1
    w = np.ones(count)
    w[1:-1:2],w[2:-1:2] = 4.,2.
    return w/w.sum()


def values(profiles,h):
    """Return width, exact area and tabulated wetted perimeter on each knot."""
    z,w,p = (np.asarray(x,dtype=float) for x in zip(*profiles))
    assert (z==z[0]).all() and (np.diff(z[0])>0.).all()
    assert (w>=0.).all() and (p>=0.).all() and z[0,0]<h<=z[0,-1]
    j = z[0].searchsorted(h)-1
    d = np.diff(z[0])
    u = (h-z[0,j])/d[j]
    b = w[:,j]+u*(w[:,j+1]-w[:,j])
    perimeter = p[:,j]+u*(p[:,j+1]-p[:,j])
    a = .5*((w[:,:j]+w[:,1:j+1])@d[:j]+(w[:,j]+b)*(h-z[0,j]))
    assert np.all((b>0.)&(a>0.)&(perimeter>0.))
    return b,a,perimeter


def resistance(q,n):
    _,a,p = q
    return n*n*p**(4./3.)/a**(10./3.)


def distribute(intervals,multiple):
    """Preserve Simpson moments with a nonnegative longitudinal partition.

    On every original interval the upstream hat vanishes after the first
    third. The downstream hat begins at two thirds. The center receives the
    remainder. Their integrals are 1/6, 1/6 and 2/3 respectively.
    """
    assert multiple%3==0 and intervals>=1
    weights = np.zeros((intervals*multiple*2+1,2*intervals+1))
    x = np.linspace(0.,1.,2*multiple+1)
    a,b = np.maximum(1.-3.*x,0.),np.maximum(3.*x-2.,0.)
    for i in range(intervals):
        rows = slice(i*multiple*2,(i+1)*multiple*2+1)
        weights[rows,i*2:i*2+3] = np.stack([a,1.-a-b,b],axis=1)
    assert (weights>=0.).all()
    np.testing.assert_allclose(weights.sum(axis=1),1.,rtol=0.,atol=1.e-14)
    np.testing.assert_allclose(quadrature(len(weights))@weights,quadrature(2*intervals+1),
                               rtol=0.,atol=1.e-14)
    return weights


def remap(shapes,matrix):
    z,w,p = (np.asarray(x,dtype=float) for x in zip(*shapes))
    assert (z==z[0]).all() and (matrix>=0.).all()
    weights = quadrature(len(matrix))
    target = quadrature(len(shapes))
    np.testing.assert_allclose(weights@matrix,target,rtol=0.,atol=1.e-13)
    new_width,new_perimeter = matrix@w,matrix@p
    for prior,new in ((w,new_width),(p,new_perimeter)):
        # Every tabulated ordinate and thus its entire linear interpolation
        # and integrated area are conserved, not just a reference waterline.
        np.testing.assert_allclose(weights@new,target@prior,rtol=1.e-12,atol=1.e-12)
        np.testing.assert_array_equal(prior[[0,-1]],new[[0,-1]])
    return [(z[0].tolist(),wi.tolist(),pi.tolist()) for wi,pi in zip(new_width,new_perimeter,strict=True)]


def surveys(code):
    return [r for r in table(SURVEY/"normal.csv") if r["site"]==code]


def cuts(rows,h=REFERENCE,name="primary"):
    return [r for r in rows if r["method"]==name and r["location"]=="transect"
            and float(r["water_m"])==h and r["status"]=="wet"]


def mapping(net,code,observed):
    """Redistribute each donor profile only among resolved interior points."""
    length,old = section(net,code)
    n = net.channels[net.channel_ids.index(CHANNELS[code])][3]
    base = distribute(KNOTS[code],REFINE[code])
    mesh = remap(old,base)
    x = np.linspace(0.,1.,len(mesh))
    along = np.array([float(r["fraction"]) for r in observed])
    measured = np.array([float(r["area"]) for r in observed])
    extent = np.array([float(r["span_m"])/float(r["plan_length_m"]) for r in observed])
    assert (np.diff(along)>0.).all() and len(along)>3 and (measured>0.).all()
    # No interpolation across a missing cut. For the withheld comparison
    # a missing in-between interval remains the grid-only control.
    ix = abs(x[:,None]-along[None,:]).argmin(axis=1)
    eligible = (abs(x-along[ix])<=(.5*extent[ix]+1.e-13)) & (x>0.) & (x<1.)
    assert not eligible[0] and not eligible[-1] and eligible.any()
    area = values(mesh,REFERENCE)[1]
    desired = measured[ix]/area
    changed = base.copy()
    weights = quadrature(len(mesh))
    for k in range(base.shape[1]):
        active = eligible & (base[:,k]>0.)
        if not active.any():
            continue
        mass = weights[active]*base[active,k]
        scale = desired[active]
        changed[active,k] *= scale*(mass.sum()/(mass@scale))
    np.testing.assert_array_equal(base[~eligible],changed[~eligible])
    distributed = remap(old,changed)
    def drag(profiles):
        return quadrature(len(profiles))@resistance(values(profiles,REFERENCE),n)
    factor = float(drag(distributed)/drag(mesh))
    assert np.isfinite(factor) and factor>0.
    variants = dict(original=(n,old),grid=(n,mesh),distributed=(n,distributed),
                    equivalent=(n*np.sqrt(factor),old))
    meta = dict(length=length,factor=factor,changed=int(eligible.sum()),
                minimum=float(changed.sum(axis=1).min()),maximum=float(changed.sum(axis=1).max()),
                first_changed=float(x[eligible].min()),last_changed=float(x[eligible].max()),
                donor_residual=float(np.max(abs(weights@changed-quadrature(len(old))))))
    return variants,meta
