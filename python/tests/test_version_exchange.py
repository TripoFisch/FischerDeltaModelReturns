"""A reversible channel, estuary and shelf. All boundaries are synthetic."""
from copy import deepcopy
from io import BytesIO
import json
import os
import shutil
from types import SimpleNamespace

import fdmr_py
import numpy as np
import pytest

from fdmr_runner import publish, version_exchange as exchange
from fdmr_runner.native.fields import TRANSPORT, layout
from test_native_fields import fdf


def test_lossless_velocity_fields():
    raw = fdf(cols=[("v", "m/s", 1, list(range(8))),
                    ("level", "m", 1, [2, 3, 1, -32768, 1, 1, 1, 1]),
                    ("u", "m/s", 1, list(range(8)))])
    source = layout(BytesIO(raw))
    u, v = [c.decode(source.raw(raw, c)).copy() for c in [source.column("u"), source.column("v")]]
    u[1, 0, 2] = -2.324
    v[1, 0, 1] = 1.8323
    data = source.replace_velocities(raw, u, v)
    result = layout(BytesIO(data))
    for name, values in (("v", v), ("u", u)):
        assert not result.column(name).quantized
        assert result.raw(data, result.column(name)).tobytes() == values.tobytes()
    assert source.raw(raw, source.column("level")).tobytes() == result.raw(data, result.column("level")).tobytes()
    for broken in (u[0], u.astype(float), u * np.nan):
        with pytest.raises(ValueError):
            source.replace_velocities(raw, broken, v)
    for invalid in (raw[:-1], raw + b"x", raw.replace(b"test", b"else")):
        with pytest.raises(ValueError):
            source.replace_velocities(invalid, u, v)


def test_incompatible_transport_rejected():
    cols = [("u","m/s"), ("v","m/s"), ("level","m")] + [(key,"m3/s") for key in sorted(TRANSPORT)]
    make = [(name, unit, 0, [0.] * 8) for name, unit in cols]
    with pytest.raises(ValueError, match="transport"):
        layout(BytesIO(fdf(cols=make)))
    raw = fdf(cols=make, version=2)
    uv = np.zeros((2, 1, 4), np.float32)
    with pytest.raises(ValueError, match="FDF1"):
        layout(BytesIO(raw)).replace_velocities(raw, uv, uv)


def graph():
    handoffs = [{"from": "channel", "to": "lagoon"}, {"from": "lagoon", "to": "sea"}]
    region = SimpleNamespace(handoffs=handoffs)
    cut = dict(element=0, at=.25, inside="down", x=0., y=150.)
    joins = [dict(handoffs[0], cuts=[cut]), dict(handoffs[1], meshes=True, shared=3, edges=3)]
    entries = [dict(id="channel", network=True, dims=1), dict(id="lagoon", dims=2), dict(id="sea", dims=2)]
    return region, dict(handoffs=joins, reaches=entries)


def test_dependent_chain():
    region, index = graph()
    assert exchange.dependency(region, index, {"other"}) is None
    assert exchange.dependency(region, index, {"channel"}) == ("channel", "lagoon", "sea")
    for r in ("lagoon", "sea"):
        with pytest.raises(ValueError):
            exchange.dependency(region, index, {"channel", r})
    for i in range(2):
        invalid = deepcopy(index)
        invalid["handoffs"].pop(i)
        with pytest.raises(ValueError):
            exchange.dependency(region, invalid, {"channel"})


def rectangle(reach, offset, upstream, outlet):
    x = [float(i*100+offset) for j in range(4) for i in range(4)]
    y = [float(j*100) for j in range(4) for i in range(4)]
    tri = []
    for j in range(3):
        for i in range(3):
            k = i+4*j
            tri.extend([[k,k+1,k+5],[k,k+5,k+4]])
    edges = {upstream: [[k,k+4] for k in (0,4,8)], outlet: [[k,k+4] for k in (3,7,11)]}
    return dict(reach=reach, dims=2, x=x, y=y, lon=x, lat=y, depth_m=[10.]*16, triangles=tri, edges=edges)


def field(root, name, day, t, steps, fields, n, dims, layers=1, suffix=""):
    key = name + suffix.replace(".",":")
    fdmr_py.write_field_file(str(root/name/(day+suffix+".fdf")), key, dims, n, layers, steps,
                             t, 3600, [(k,u,True,list(x)) for k,u,x in fields])


def cycle(parent, *, same=False):
    region, index = graph()
    first = "2026-01-01T00:00Z"
    dates = [f"2026-01-{i:02d}" for i in range(1,17)]
    index.update(region="test", now=first, cycle=first, created="2026-01-01T01:15Z",
                 publication_token="test", time=dict(days=dates, start=first, step_s=3600))
    net, bay, sea = index["reaches"]
    net.update(elements=1, fields=["flow_up","flow_down"])
    bay.update(outflow_correction={
        "method": "hourly depth-weighted potential flow with conservative boundary velocities",
        "crossings":[{"channel":101,"edges":3}]})
    sea.update(join_correction={"method":"section-discharge-v1", "edge_count":3})
    geo = [dict(reach="channel", dims=1, nodes=[{"id":12},{"id":16}], elements=[dict(id=101,up=12,down=16)]),
           rectangle("lagoon",0,"channel","sea"),rectangle("sea",300,"lagoon","open")]
    (parent/"geometry").mkdir(parents=True)
    for e,g in zip(index["reaches"],geo,strict=True):
        e.update(time=deepcopy(index["time"]), now=first)
        if e["dims"]==2:
            e.update(fields=["u","v","level"], elements=16,
                     views=dict(file="views", names=["top","bed"], fields=["u","v"],days=dates[:1]))
        name = e["id"]
        (parent/name).mkdir()
        (parent/"geometry"/(name+".json")).write_text(json.dumps(g))
    alt = parent/"versions/alt"
    (alt/"channel").mkdir(parents=True)
    shutil.copytree(parent/"geometry",alt/"geometry")
    for i, day in enumerate(dates):
        stamp = int(exchange._epoch(first)+86400*i)
        for root in (parent,alt):
            up = np.tile([3.,-3.],12) if root==alt and not same else np.zeros(24)
            field(root,"channel",day,stamp,24,[("flow_up","m3/s",up),("flow_down","m3/s",up/3)],1,1)
            field(root,"channel",day,stamp,24,[("q","m3/s",np.zeros(48))],2,1,suffix=".nodes")
        for name in ("lagoon","sea"):
            carrier = [("u","m/s",np.zeros(384)),("v","m/s",np.zeros(384)),("level","m",np.zeros(384))]
            field(parent,name,day,stamp,24,carrier,16,2)
            if i == 0:
                views = np.repeat(np.tile([.1,-.1],24),16)
                field(parent,name,day,stamp,24,[("u","m/s",views),("v","m/s",views)],16,3,2,".views")
    for name in ("lagoon","sea"):
        shutil.copytree(parent/name,alt/name,copy_function=os.link)
    return region,index,alt,deepcopy(index)


def test_zero_increment_and_rejection(tmp_path):
    reg, base, root, alt = cycle(tmp_path,same=True)
    exchange.derive(reg,tmp_path,base,root,alt,{"channel"})
    assert base==alt
    mutations = []
    for fn in (lambda d: d.update(created="2025-12-30T00:00Z"),
               lambda d: d["reaches"][0].update(now="2026-01-01T04:00Z"),
               lambda d: d["handoffs"][0]["cuts"][0].update(inside="up"),
               lambda d: d["handoffs"][0]["cuts"][0].update(element=-1),
               lambda d: d["handoffs"][0].update(unsupported=[0])):
        d = deepcopy(base)
        fn(d)
        mutations.append(d)
    for idx in mutations:
        with pytest.raises(ValueError):
            exchange.derive(reg,tmp_path,base,root,idx,{"channel"})
    bad = root/"channel/2026-01-06.fdf"
    bad.write_bytes(bad.read_bytes()[:-1])
    with pytest.raises(ValueError):
        exchange.derive(reg,tmp_path,base,root,alt,{"channel"})
    for p in (tmp_path/"lagoon").iterdir():
        assert p.samefile(root/"lagoon"/p.name)


def test_reversal_history_and_views(tmp_path):
    reg, base, root, alt = cycle(tmp_path)
    exchange.derive(reg,tmp_path,base,root,alt,{"channel"})
    assert "exchange_increment" not in base["reaches"][1]
    for e in alt["reaches"][1:]:
        meta = e["exchange_increment"]
        assert meta["first"]=="2026-01-01T02:00:00Z"
        assert meta["last"]=="2026-01-15T00:00:00Z"
        assert meta["max_inlet_error_m3_s"]<.001 and meta["max_net_outlet_error_m3_s"]<.001
        x, y = tmp_path/e["id"], root/e["id"]
        assert (x/"2026-01-16.fdf").samefile(y/"2026-01-16.fdf")
        for name in ("2026-01-01.fdf","2026-01-01.views.fdf"):
            assert not (x/name).samefile(y/name)
            before, after = [(d/name).read_bytes() for d in [x,y]]
            a, b = layout(BytesIO(before)),layout(BytesIO(after))
            for k in ("u","v"):
                original = a.column(k).decode(a.raw(before,a.column(k)))
                new = b.raw(after,b.column(k))
                assert original[:2].tobytes()==new[:2].tobytes()
                if k=="u":
                    difference = new-original
                    assert difference[2].mean()>0 and difference[3].mean()<0
                    if b.layers==2:
                        assert np.allclose(difference[:,0],difference[:,1],atol=1e-7)
    with pytest.raises(ValueError,match="different receiver"):
        exchange.derive(reg,tmp_path,base,root,alt,{"channel"})


def test_unavailable_version_fails_only_with_requested_coupling(tmp_path):
    decl = {"default":"reference","versions":{k:{"name":k,"about":k} for k in ("reference","alternate")}}
    region = SimpleNamespace(versions=decl)
    invalid = {"reaches":[]}
    with pytest.raises(ValueError, match="none of its reaches"):
        publish.publish_versions(region, tmp_path, tmp_path, invalid, {}, None, [], version_currents=True)
    assert "versions" not in invalid
    problems = []
    publish.publish_versions(region, tmp_path, tmp_path, invalid, {}, None, problems)
    assert problems and invalid["version"]=="reference"


def test_short_horizon_and_uncovered_outlet(tmp_path):
    region, base, root, alt = cycle(tmp_path)
    short = deepcopy(alt)
    short["reaches"][0]["time"]["days"] = short["reaches"][0]["time"]["days"][:14]
    for d in (15,16):
        for p in (root/"channel").glob(f"2026-01-{d:02d}*.fdf"):
            p.unlink()
    with pytest.raises(ValueError, match="incomplete clocks"):
        exchange.derive(region,tmp_path,base,root,short,{"channel"})
    assert all(p.samefile(root/"sea"/p.name) for p in (tmp_path/"sea").iterdir())


@pytest.mark.parametrize("issue,created", [(6*3600+900, 8*3600), (18*3600+900, 19*3600),
                                            (6*3600+900, 6*3600+1200), (6*3600, 6*3600)])
def test_public_interpolation_bracket(issue, created):
    t = exchange._window(0, issue, created, 3600)
    assert created < t[0] <= created + 3600
    assert t[-1]-3600 < issue + 14*86400 <= t[-1]
    assert all(np.diff(t)==3600)
    assert t[-1]-t[0] <= 14*86400


def test_expired_issue():
    with pytest.raises(ValueError, match="no unissued"):
        exchange._window(0, 3600, 3600+14*86400, 3600)


def test_open_boundary_rounds_final_velocity_on_sign_change():
    # Two equal wet exterior edges meet at node 7. Their outward-normal
    # discharge changes by 1,000 m³/s per 1 m/s at that node.
    g = rectangle("sea", 0, "inlet", "open")
    mesh = SimpleNamespace(x=np.array(g["x"]), y=np.array(g["y"]),
                           tri=np.array(g["triangles"]), edges=g["edges"])
    depth = np.full((1,16), 10.)
    base = np.zeros((1,2,16), dtype="<f4")
    du = np.zeros(base.shape, dtype=float)
    base[0,0,7] = -.01587241142988205
    start = float(base[0,0,7])
    exact = .0014915107356230743
    du[0,0,7] = exact-start
    lower = np.nextafter(np.float32(exact), np.float32(-np.inf))
    target = np.array([[1000.*(float(lower)-start)]])
    assert exchange._round_outlet(mesh, depth, base, du, target) == 1
    assert np.float32(start+du[0,0,7]) == lower
    assert np.count_nonzero(du) == 1

    # Under severe cancellation, the neighbour may not be representable by
    # an increment in double precision. Do not count or apply such a move.
    base[0,0,7] = 1.
    du[0,0,7] = -1. + 3.1e-10
    previous = du.copy()
    assert exchange._round_outlet(mesh, depth, base, du, np.array([[-1000.]])) == 0
    assert np.array_equal(previous, du)
