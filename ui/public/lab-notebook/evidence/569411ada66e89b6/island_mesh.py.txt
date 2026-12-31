"""Private geometry variants above Ryer Ferry. Nothing here changes the live grid."""
import math

import numpy as np
from fdmr_plugins.dsm2 import operate
from fdmr_plugins.tidal_network import _blend

from passage import G, ACRE, FT
from native_pools import insert
from native_replay import volume
from mapped import attach

OPTIONS = ("plain","stair","narrow","north","limited","redistribute",
           "south","combined","paired","coupled")
PROSPECT = ("paired","coupled")
FULL = ("combined","coupled")
SPLITS = (0.,.11123131482452694,.2,.4,.6,.8,1.)
LENGTH = 3737.026198226477
MTL = 4.22*FT
USGS = .3016761950183911
PRIMARY = .15821285120633133
LINK = (("island","west"),("island","east"))


def shag(index):
    return 401 if index==0 else ("shag",index)


def divide(net,run):
    """Keep the old section endpoints and the unsplit portions of all five segments."""
    j = net.channel_ids.index(401)
    u,v,length,n,sections = net.channels[j]
    assert net.node_ids[u]==319 and net.node_ids[v]==321
    assert len(sections)==6 and len(net.midpoints[j])==5
    mesh = [s for pair in zip(sections[:-1],net.midpoints[j],strict=True) for s in pair]+[sections[-1]]

    def point(x):
        t = 10.*x
        if abs(t-round(t))<1.e-9:
            return mesh[round(t)]
        k = int(t)
        return _blend(mesh[k],mesh[k+1],t-k)

    z,q = [np.interp(SPLITS,np.arange(6)/5.,a) for a in run.initial[1][j]]
    nodes = [u]+[insert(net,run,shag(k),z[k]) for k in range(1,6)]+[v]
    for k,span in enumerate(np.diff(SPLITS)):
        a,b = SPLITS[k:k+2]
        seq = nodes[k],nodes[k+1],length*span,n,[point(a),point(b)]
        mid = [point(.5*(a+b))]
        start = z[k:k+2].tolist(),q[k:k+2].tolist()
        if k==0:
            net.channels[j],net.midpoints[j],run.initial[1][j] = seq,mid,start
        else:
            net.channel_ids.append(shag(k))
            net.channels.append(seq)
            net.midpoints.append(mid)
            run.initial[1].append(start)
    total = sum(net.channels[net.channel_ids.index(shag(k))][2] for k in range(6))
    assert abs(total-length)<1.e-7
    return nodes


def across(net,run,contact,mode):
    """Rescale the Liberty Cut entry profile horizontally at fixed mean tide."""
    j = net.channel_ids.index(399)
    stop,_,_,rough,sections = net.channels[j]
    assert net.node_ids[stop]==317
    z,w,p = map(np.asarray,sections[0])
    fraction = (30. if mode=="narrow" else 60.)/np.interp(MTL,z,w)
    # Resolve each monotone bank increment into a horizontal component
    # and the remainder. Do not add walls to dry padding in the profile.
    ds = np.diff(p)
    assert np.all(ds>=-1.e-7)
    horizontal = np.minimum(abs(ds),abs(np.diff(w)))
    increment = np.sqrt(ds**2+(fraction**2-1.)*horizontal**2)
    bank = np.r_[0.,np.cumsum(increment)]+p[0]*fraction
    profile = z.tolist(),(fraction*w).tolist(),bank.tolist()
    z0,z1 = [run.initial[0][k] for k in (contact,stop)]
    center = insert(net,run,"stairstep",.5*(z0+z1))
    for code,u,v in zip(LINK,(contact,center),(center,stop),strict=True):
        start = [run.initial[0][k] for k in (u,v)]
        net.channel_ids.append(code)
        net.channels.append((u,v,.5*LENGTH,rough,[profile,profile]))
        net.midpoints.append([profile])
        run.initial[1].append((start,[0.,0.]))
    layers = np.r_[z[z<MTL],MTL]
    widths = np.interp(layers,*profile[:2])
    area = np.sum(np.diff(layers)*(widths[:-1]+widths[1:])*.5)
    return center,rough,float(area),float(np.interp(MTL,z,bank))


def resistance(rough,length,area,perimeter):
    """Effective area for one exit loss plus Manning head loss in series."""
    radius = area/perimeter
    head = 1.+2.*G*length*rough**2/radius**(4./3.)
    return area/math.sqrt(head)


def opening(node,coefficient):
    assert coefficient>0.
    return (node,coefficient,coefficient,-1,[])


def append(net,run,name,surface,openings,level):
    offset = len(net.pools)
    col = sum(map(len,net.pool_columns))
    net.pool_names.append(name)
    net.pools.append((surface,openings,-1))
    net.pool_columns.append(list(range(col,col+len(openings))))
    run.initial[2].insert(offset,[level]+[0.]*len(openings))


def marsh(net,run,coast,node,rough,name,footprint):
    if coast:
        bed,lo,hi = 0.,2.1,6.5
        low = 425./3.
        contacts = 3
        width = min(200.*FT,425.*ACRE/(20.*1609.344))
    else:
        bed,lo,hi = -2.,4.,6.
        low = 100.
        contacts = 5
        width = low*ACRE/contacts/math.sqrt(footprint*ACRE/contacts)
    path = math.sqrt(footprint*ACRE/contacts)
    depth = MTL-bed*FT
    c = contacts*resistance(rough,path,width*depth,width+2.*depth)
    surface = [v*FT for v in (bed,lo,hi,12.)],[v*ACRE for v in (low,low,footprint,footprint)]
    append(net,run,name,surface,[opening(node,c)],run.initial[0][node])


def redistribute(net,run,center,rough,area,perimeter):
    """Redistribute rather than duplicate the existing Liberty storage curve."""
    i = net.pool_names.index("liberty")
    original,terms,idx = net.pools[i]
    assert len(terms)==1 and net.node_ids[terms[0][0]]==322 and idx<0
    assert not any(k==i for k,_,_ in run.params)
    z,wet = original
    h = run.initial[2][i][0]
    south = z,[a*(2./3.) for a in wet]
    north = z,[a/3. for a in wet]
    t = np.r_[z,h]
    np.testing.assert_allclose(volume(south,t)+volume(north,t),volume(original,t),rtol=1.e-13)
    inlet_length = math.sqrt(np.interp(MTL,*north))
    entry = resistance(rough,inlet_length,area,perimeter)
    # Half the area-equivalent width along the observed roughly 10 km axis.
    width = np.interp(MTL,*original)/10000./2.
    exchange = resistance(rough,inlet_length,width*1.,width+2.)
    # Split the required total head loss between two contacts in series.
    internal = opening(insert(net,run,"liberty_transfer",h),exchange*math.sqrt(2.))
    net.pools[i] = south,[*terms,internal],idx
    net.pool_columns[i].append(sum(map(len,net.pool_columns)))
    run.initial[2][i].append(0.)
    append(net,run,"liberty_north",north,[opening(center,entry),internal],h)


def connect(net,run,op,specs,mode):
    assert mode in OPTIONS and not net.links
    assert net.flooded_names==["new_hope","west_of_snodgrass"]
    old = len(net.pools)
    assert all(e<old for e,_,_ in run.params)
    nodes = divide(net,run)
    if mode not in ("plain","paired"):
        center,rough,area,perimeter = across(net,run,nodes[1],mode)
        if mode in ("north","limited",*FULL):
            marsh(net,run,False,center,rough,"lower_yolo",1226. if mode=="limited" else 1682.)
        if mode in ("redistribute",*FULL):
            redistribute(net,run,center,rough,area,perimeter)
        if mode in ("south",*FULL):
            for k in (3,4,5):
                marsh(net,run,True,nodes[k],rough,"lookout_"+str(k),3164./3.)
    shift = len(net.pools)-old
    specs["gate_elements"] = [(k+shift,name) for k,name in specs["gate_elements"]]
    op.sections = net.channels
    if mode in PROSPECT:
        attach(net,run,op,specs,"mapped")
    # A new opening changes element offsets even for older pools downstream.
    pos = 0
    for name,size in zip(net.pool_names,operate.pool_sizes(net,specs),strict=True):
        op.pool_at[name.lower()] = pos
        pos += size+1
    columns = [k for group in net.pool_columns for k in group]
    assert sorted(columns)==list(range(len(columns)))
    assert len(run.initial[2])==len(net.pools)+len(specs["gates"])+len(net.flooded)
    assert all(j==len(net.pools)+k for k,(j,_) in enumerate(specs["gate_elements"]))
