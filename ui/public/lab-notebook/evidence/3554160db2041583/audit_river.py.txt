"""Audit the two consecutive physical river accounts on the six approved starts."""
from functools import partial
from pathlib import Path
from unittest.mock import patch
import json
import sys

import h5py
import numpy as np

from branch_projection import DAYS,NAMES,LOCATIONS,PRIOR,weights,read
from common_water import STATIONS,FT,CFS
from control import ARCHIVE,CASES,digest,origin,opened,project
from fdmr_plugins.dsm2 import network
from fourpt import quadrature
from storage_flow import vertical
from common_water import places
from island_run import budget,projected
from section_run import modified
import island_mesh

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parent/"steamboat_projection_20261231"
CHANNELS = (*range(414,424),379,383,365,366)
STATIONS_USED = ("FPT","SUT","SSS","SDC","DLC","GSS","GES")
NODES = tuple(range(335,344))
GATE = "delta_cross_channel"
LIMIT = .001
POS = weights()


def graph(net,tf,specs=None):
    nodes = {}
    ch = {}
    for node in NODES:
        i = net.node_ids.index(node)
        channels = {"incoming":[],"outgoing":[]}
        for code,(u,v,*_) in zip(net.channel_ids,net.channels,strict=True):
            if i in (u,v):
                channels["incoming" if i==v else "outgoing"].append(code)
        assert all(not any(v[0]==i for v in openings) for _,openings,_ in net.pools)
        nodes[node] = channels
    if specs is None:
        links = net.links
        a,b = links[net.gate_names.index(GATE)][:2]
    else:
        # The operated solver replaces a prescribed link with a device.
        # Its first node is the device's own node. The channel orientation stays fixed.
        assert not net.links and not net.gate_names
        names = [name for _,name in specs["gate_elements"]]
        assert names.count(GATE)==1
        links = specs["gates"]
        b,a = links[names.index(GATE)][:2]
        contacts = [(name,net.node_ids[row[0]]) for name,area in zip(net.flooded_names,net.flooded,strict=True)
                    for row in area[5] if net.node_ids[row[0]] in NODES]
        assert contacts==[("west_of_snodgrass",342)]
    j = net.channel_ids.index(365)
    assert net.node_ids[a]==342 and b==net.channels[j][0] and net.node_ids[b]==("gate",GATE)
    assert sum(k for k in (node in NODES for x in links for node in
                           (net.node_ids[x[0]],net.node_ids[x[1]])))==1
    nodes[342]["outgoing"].append(365)
    branches = {339:[379],340:[383],342:[365],343:[366]}
    for node in NODES:
        expected = 414+(node-335)
        assert nodes[node]["incoming"]==[expected]
        assert sorted(nodes[node]["outgoing"])==sorted([expected+1,*branches.get(node,[])])
    for c in CHANNELS:
        j = net.channel_ids.index(c)
        u,v,length,_,sections = net.channels[j]
        ch[c] = dict(start=net.node_ids[u],end=net.node_ids[v],length=float(length),index=j,points=len(sections))
    with h5py.File(tf,"r") as h:
        for r in h["hydro/geometry/node_flow_connections"]:
            node = int(r["ext_node_no"])
            if node not in NODES:
                continue
            assert r["flow_type"].decode().strip().lower()=="qext"
            name = r["flow_name"].decode().strip().lower()
            col = int(r["flow_index"])-1
            assert h["hydro/geometry/qext"][col]["name"].decode().strip().lower()==name
            nodes[node].setdefault("sources",{})[name] = col
    for node in NODES:
        names = {f"dicu_{p}_{node}" for p in ("div","drain","seep")}
        if node==335:
            names.add("reg_san")
        assert set(nodes[node]["sources"])==names
    return dict(nodes=nodes,channels=ch,gate=GATE,collapsed_at=342)


def read_fields(base,day,method):
    tf = base/ARCHIVE
    d = CASES[day]
    ticks = np.arange(d["issue"],d["last"]+1,300)
    first = origin(tf,ticks)
    net,run = network.read(tf,first,2)
    chart = graph(net,tf)
    numbers = np.array([net.channel_ids.index(c) for c in CHANNELS])
    if method=="dsm":
        with h5py.File(tf,"r") as f:
            data = f["hydro/data"]
            window = slice(first,first+len(ticks))
            lengths_ft = f["hydro/input/channel"]["length"][numbers].astype(float)
            q = data["channel flow"][window][:,numbers,:].astype(float)*CFS
            volumes = data["channel avg area"][window][:,numbers].astype(float)*(lengths_ft*CFS)
            source = data["qext flow"][window].astype(float)*CFS
            levels = {}
            points = f["hydro/geometry/hydro_comp_point"][:]
            for c,j in zip(CHANNELS,numbers,strict=True):
                group = sorted((float(r["distance"]),int(r["comp_index"])-1)
                               for r in points if int(r["channel"])==j+1)
                assert len(group)==len(net.channels[j][4])
                levels[c] = data["inst water surface"][window,[k for _,k in group]].astype(float)*FT
        return chart,net,ticks,q,volumes,source,levels
    clock,grid,old,levels = opened(day)
    if method=="base":
        w = old
    else:
        del old,levels
        assert method in ("paired","coupled")
        def intervention(net,run,op,specs):
            island_mesh.connect(net,run,op,specs,mode=method)
            assert graph(net,tf,specs)==chart
        with patch.object(island_mesh,"across",partial(modified,variant="distributed")):
            net,run,w,p,e,z,sizes = project(base,clock,grid,intervention)
        previous = read(PRIOR/"receipt.json")["details"][day][method]
        check = budget(net,run,w,p,e,z,sizes,method)
        assert check["balances"] and all(previous[k]==v for k,v in check.items())
        assert len(p.flow_parts)==previous["divided_steps"]
        expected = projected(net,w,p,clock,day,method)
        from io import BytesIO
        import hashlib
        buf = BytesIO()
        np.savez(buf,**expected)
        assert hashlib.sha256(buf.getbuffer()).hexdigest()==previous["projection"]
        levels = p.z
        assert [net.channel_ids[j] for j in numbers]==list(CHANNELS)
    ix = np.searchsorted(clock,ticks)
    np.testing.assert_array_equal(clock[ix],ticks)
    # The historical Sturgeon grid adds one contact in this reach. Verify its actual
    # signed bank flux on every step. A wet breach cannot be omitted from the budget.
    assert len(grid.net.basins)==len(w.basin_flow)==2
    touched = []
    for basin,block in zip(grid.net.basins,w.basin_flow,strict=True):
        stations = np.array([grid.node_ids[i] for i in basin.bank_node])
        banks = block[:,len(basin.face_a):]
        assert banks.shape==(len(clock),len(stations))
        selected = np.isin(stations,NODES)
        if selected.any():
            touched.extend(np.unique(stations[selected]).tolist())
            assert np.all(banks[ix[1:]][:,selected]==0.)
    assert touched==[342]
    q = w.flow[ix[:,None],numbers[None,:]].astype(float)
    volumes = w.volume[ix[:,None],numbers[None,:]].astype(float)
    source = w.qext[ix].astype(float)
    surfaces = {c:levels[j][ix].astype(float) for c,j in zip(CHANNELS,numbers,strict=True)}
    return chart,net,ticks,q,volumes,source,surfaces

PATHS = {
    "upper":((335,336,337,338,339,340,341),{"FPT":1,"SDC":-1,"SUT":-1,"SSS":-1}),
    "lower":((342,343),{"SDC":1,"DLC":-1,"GSS":-1,"GES":-1}),
}
SOURCES = ("div","seep","drain","reg_san")
TAGS = ("trunk","connector","entrance","partial","total","native","table","div","seep","drain",
        "reg_san","external","nodes","remainder","balance")


def storage(net,ch,levels):
    j = net.channel_ids.index(ch)
    _,_,length,_,sections = net.channels[j]
    m = len(sections)
    assert levels.shape[1]==m
    points = list(range(2*m-1))
    points[::2] = sections
    points[1::2] = net.midpoints[j]
    z = np.empty((len(levels),len(points)))
    z[:,::2] = levels
    z[:,1::2] = .5*(levels[:,1:]+levels[:,:-1])
    area = np.column_stack([vertical(section,z[:,k])[1] for k,section in enumerate(points)])
    return length*(area@quadrature(len(points)))


def residual(flux,denom):
    assert np.isfinite(flux).all() and np.isfinite(denom).all()
    gross = float(denom.sum())*300.
    mismatch = float(abs(flux).sum())*300.
    return dict(total_m3=float(flux.sum()*300.),rms_m3s=float(np.mean(flux**2)**.5),
                max_m3s=float(abs(flux).max()),absolute_m3=mismatch,through_m3=gross,
                fraction=mismatch/gross if gross>0. else None,passed=mismatch<=LIMIT*gross)


def chain(chart,net,q,volumes,source,levels):
    flux = {}
    checks = {"channel":{},"node":{}}
    ends = {}
    for j,ch in enumerate(CHANNELS):
        ends[ch] = q[1:,j]
        gross = .5*abs(ends[ch]).sum(axis=1)
        water = volumes[:,j]
        table = storage(net,ch,levels[ch])
        assert water.min()>0. and table.min()>0.
        change = np.column_stack([ends[ch][:,0]-ends[ch][:,1],np.diff(water)/300.,np.diff(table)/300.])
        checks["channel"][ch] = dict(native=residual(change[:,1]-change[:,0],gross),
                        table=residual(change[:,2]-change[:,0],gross),
                        volume_max_m3=float(abs(table-water).max()),
                        initial_m3=float(water[0]),final_m3=float(water[-1]),
                        input_m3=float(change[:,0].sum()*300.))
        flux[ch] = change
    for node,row in chart["nodes"].items():
        incoming = [ends[c][:,1] for c in row["incoming"]]
        outgoing = [ends[c][:,0] for c in row["outgoing"]]
        extra = {k:source[1:,col] for k,col in row["sources"].items()}
        gross = .5*sum(abs(v) for v in [*incoming,*outgoing,*extra.values()])
        err = sum(incoming)+sum(extra.values())-sum(outgoing)
        checks["node"][node] = residual(err,gross)
        flux[node] = {k:extra.get(f"dicu_{k}_{node}",extra.get(k,0.)) for k in SOURCES}
        flux[node]["nodes"] = err
    return flux,checks


def partition(path,pos):
    if path=="upper":
        return dict(trunk={i:1. for i in [415,416,417,418,420]},connector={419:1.},
                    entrance={379:POS[pos]["SUT"],383:POS[pos]["SSS"]},partial={414:.5,421:.5})
    return dict(trunk={422:1.},connector={},entrance={},partial={421:.5,365:.5,366:.5,423:.5})


def account(path,pos,flux,checks):
    nodes,signs = PATHS[path]
    limits = partition(path,pos)
    model = {}
    all_rates = np.zeros_like(flux[414])
    valid = [checks["node"][node]["passed"] for node in nodes]
    for tag,parts in limits.items():
        rates = np.zeros_like(all_rates)
        for ch,fraction in parts.items():
            rates += fraction*flux[ch]
            for test in ("native","table"):
                valid.append(checks["channel"][ch][test]["passed"])
        all_rates += rates
        model[tag] = rates[:,0]
    model["total"],model["native"],model["table"] = all_rates.T
    for k in (*SOURCES,"nodes"):
        model[k] = sum(flux[node][k] for node in nodes)+np.zeros(len(all_rates))
    model["external"] = sum(model[k] for k in SOURCES)
    model["remainder"] = model["total"]-model["native"]
    model["balance"] = model["total"]-model["external"]+model["nodes"]
    return np.column_stack([model[k] for k in TAGS]),all(valid)


def station_rates(q,pos):
    station = {}
    for name in STATIONS_USED:
        i = list(STATIONS).index(name)
        assert places()[i]==.5
        x = POS[pos].get(name,.5)
        cols = q[:,CHANNELS.index(STATIONS[name])]
        station[name] = (1.-x)*cols[:,0]+x*cols[:,1]
    return station

def run(base,history,out,day,method):
    assert day in DAYS and method in NAMES
    original = history/(day+"-"+method+".npz")
    receipt = read(CONTROL/"receipt.json")
    assert receipt["points"]==POS
    lock = receipt["locks"][day]["records"][method]
    assert digest(original)==lock["projection"] and lock["water"]==CASES[day]["water_sha256"]
    with np.load(original,allow_pickle=False) as f:
        control = {k:f[k] for k in f.files}
    out.mkdir(mode=0o700,exist_ok=True)
    card = out/(day+"-"+method+".json")
    data = card.with_suffix(".npz")
    assert not card.exists() and not data.exists()
    chart,net,ticks,q,volumes,source,levels = read_fields(base,day,method)
    assert ticks[0]==CASES[day]["issue"]
    np.testing.assert_array_equal(ticks[3::3],control["t"])
    flux,checks = chain(chart,net,q,volumes,source,levels)
    fields = dict(t=control["t"])
    valid = {}
    for pos in LOCATIONS:
        station = station_rates(q[1:],pos)
        for name,value in station.items():
            j = list(STATIONS).index(name)
            np.testing.assert_array_equal(value[2::3],control[pos][:,j,0])
        fields[pos] = np.column_stack([station[s][2::3] for s in STATIONS_USED])
        for path,(_,signs) in PATHS.items():
            outflow = sum(w*station[k] for k,w in signs.items())
            account_rows,passed = account(path,pos,flux,checks)
            np.testing.assert_allclose(outflow,account_rows[:,-1],atol=1.e-9,rtol=0.)
            fields[pos+"_"+path] = account_rows[2::3]
            assert valid.setdefault(path,passed)==passed
    meta = dict(day=day,method=method,water=lock["water"],control=lock["projection"],
                checks=checks,steps=len(ticks)-1,passes=valid,graph=chart)
    with data.open("xb") as f:
        np.savez_compressed(f,**fields)
    meta["digest"] = digest(data)
    with card.open("x") as f:
        json.dump(meta,f,allow_nan=False,indent=2)
        f.write("\n")
    print(day,method,valid,flush=True)


if __name__=="__main__":
    for pair in sys.argv[4:]:
        run(*(Path(x) for x in sys.argv[1:4]),*pair.split(":"))
