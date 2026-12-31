"""Same-reach alternative with a native, nondredged side channel and two linked surfaces."""
import numpy as np
from numpy.polynomial.legendre import leggauss

from fdmr_plugins.tidal_network import _blend
from passage import FT, G, ACRE
from native_pools import insert, surface

OPTIONS = ("plain", "mapped", "direct", "shallow", "deep", "plain_up", "upstream", "plain_down", "downstream")
NULL = {"upstream":"plain_up", "downstream":"plain_down"}
WIDTH = {"shallow":(24.,5.,2.), "deep":(41.,8.,1.5)}


def locations(code):
    if code in ("upstream","plain_up"):
        return .36,.69
    if code in ("downstream","plain_down"):
        return .44,.77
    assert code in OPTIONS
    return .40,.73


def section(code):
    """Invert level relative to NAVD88 and visible width at a provisional reference tide."""
    width,depth,bank = WIDTH.get(code,(38.,6.5,1.75))
    bed = -depth*FT
    z = np.array([bed,0.,4.3*FT,5.,10.])
    bottom = width-2*bank*(4.3*FT-bed)
    w = bottom+2*bank*(z-bed)
    p = bottom+2*np.hypot(1.,bank)*(z-bed)
    assert bottom>0 and abs(w[2]-width)<1.e-9
    return z.tolist(),w.tolist(),p.tolist()


def controls(roughness, nodes):
    """Integrated steady losses for the permit widths, unchanged reference depths."""
    t,w = leggauss(nodes)
    x = (t[:,None]+1.)/2
    width = FT*((1.-x)*np.array([510.,394.,220.])+x*67.5)
    depth = FT*((1.-x)*np.array([8.9,8.3,8.3])+x*7.8)
    section = (width+2*depth)*depth
    radius = section/(width+2*np.sqrt(5.)*depth)
    sizes = np.sqrt(ACRE*np.array([1146.95,223.2]))/2
    length = np.r_[sizes,sizes.sum()]
    exit_area = (67.5+2*7.8)*7.8*FT**2
    friction = length*roughness**2*(.5*w@(1./(section**2*radius**(4./3.))))
    return friction+1./(2.*G*exit_area**2)


def partition(net, run, f):
    """Keep prescribed river sections and every old point as a new segment endpoint."""
    j = net.channel_ids.index(390)
    u,v,length,rough,sections = net.channels[j]
    assert len(sections)==4 and len(net.midpoints[j])==3
    assert not any(s[0] in (u,v) for s in run.stage)
    old = [s for pair in zip(sections[:-1],net.midpoints[j],strict=True) for s in pair]+[sections[-1]]
    def virtual(x):
        y = x*6.
        if abs(y-round(y)) < 1.e-12:
            return old[round(y)]
        m = int(y)
        return _blend(old[m],old[m+1],y-m)
    knots = np.array([0.,1./3.,f[0],2./3.,f[1],1.])
    assert (np.diff(knots)>0).all()
    z,q = [np.interp(knots,np.arange(4)/3.,a) for a in run.initial[1][j]]
    nodes = [u]+[insert(net,run,("leg",m),z[m]) for m in range(1,5)]+[v]
    for m,span in enumerate(np.diff(knots)):
        a,b = knots[m:m+2]
        channel = nodes[m],nodes[m+1],length*span,rough,[virtual(a),virtual(b)]
        mid = [virtual((a+b)/2.)]
        start = z[m:m+2].tolist(),q[m:m+2].tolist()
        if m==0:
            net.channels[j],net.midpoints[j],run.initial[1][j] = channel,mid,start
        else:
            net.channel_ids.append(("miner",m))
            net.channels.append(channel)
            net.midpoints.append(mid)
            run.initial[1].append(start)
    assert abs(length-sum(net.channels[k][2] for k in [j,-1,-2,-3,-4])) < 1.e-7
    return [nodes[2],nodes[4]],rough


def attach(net,run,op,specs,mode):
    assert mode in OPTIONS and not net.links
    old = len(net.pools)
    initial = run.initial[2]
    assert len(initial)==old+len(specs["gates"])+len(net.flooded)
    assert all(e<old for e,_,_ in run.params)
    arms,n = partition(net,run,locations(mode))
    op.sections = net.channels
    if mode.startswith("plain"):
        return
    if mode!="direct":
        # Positive spur flow is into the restoration site.
        mouth = arms[1]
        h = run.initial[0][mouth]
        end = insert(net,run,"spur_end",h)
        profile = section(mode)
        net.channel_ids.append(("prospect","spur"))
        net.channels.append((mouth,end,617.,n,[profile,profile]))
        net.midpoints.append([profile])
        run.initial[1].append(([h,h],[0.,0.]))
        arms[1] = end
    drag = controls(n,32)
    np.testing.assert_allclose(drag,controls(n,16),rtol=1.e-6,atol=0.)
    junction = insert(net,run,"internal",np.mean([run.initial[0][k] for k in arms]))
    cross = float((G*drag[2])**-.5)
    count = sum(map(len,net.pool_columns))
    assert sorted(x for names in net.pool_columns for x in names)==list(range(count))
    for i,nd in enumerate(arms):
        throat = float((2.*G*drag[i])**-.5)
        openings = [(nd,throat,throat,-1,[]),(junction,cross,cross,-1,[])]
        net.pools.append((surface(i,"tidal"),openings,-1))
        net.pool_names.append(("prospect_north","prospect_south")[i])
        net.pool_columns.append([count+2*i,count+2*i+1])
        initial.insert(old+i,[run.initial[0][nd],0.,0.])
    specs["gate_elements"] = [(i+2,name) for i,name in specs["gate_elements"]]
    assert all(e==old+2+i for i,(e,_) in enumerate(specs["gate_elements"]))
    assert len(initial)==len(net.pools)+len(specs["gates"])+len(net.flooded)
    assert op.sections is net.channels
