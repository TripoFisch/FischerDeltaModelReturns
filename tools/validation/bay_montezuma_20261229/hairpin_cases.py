"""Apply registered coefficients only at the surveyed 479 reach, preserving all other inputs."""
from pathlib import Path
from unittest.mock import patch
import json
import shutil
import sys

import numpy as np
from fdmr_plugins.dsm2 import operate

import combination_cases as combos
from marsh import CASES, HERE, MC, clock, save, sha
from western_freeze import points, FT, WORK

SCREEN=("oct03","aug19","nov02")
TRANSFER=("sep03","oct18","nov19")
ARMS=("increment","separation","longmix","finite")
READ=MC/"hairpin"
CONFIG={k:(k,False,"base") for k in ARMS}


def load(path):
    return json.loads(path.read_bytes())


def coefficients():
    ref=load(HERE/"hairpin-scale.json")
    assert ref["scalar_resolved"] and ref["faces"]==15
    assert ref["source_angles"]==sha(HERE/"western-orientation.json")
    baseline=ref["original"]
    a=ref["levels"]["1.0"]
    water=dict(original=baseline,length=ref["length"],**a["losses"],longmix=baseline,finite=baseline)
    long=a["formula"]
    D=ref["dispersion_m"]
    salt=dict(original=D,increment=D,separation=D,longmix=long["long_m"],finite=long["finite_m"])
    return water,salt


def setup():
    READ.mkdir(exist_ok=True)
    water,salt=coefficients()
    with patch.object(combos,"OPTIONS",CONFIG),patch.object(combos,"COMBINED",CONFIG):
        allocation=combos.declare()
    manifests={}
    for c in CASES:
        at=HERE/(c+"-path-proof.json")
        fp=READ/at.name
        if not fp.exists():
            shutil.copyfile(at,fp)
        assert sha(fp)==sha(at)
        manifests[c]=sha(fp)
        for k in ARMS:
            assert allocation[c][k]["assigned"]==k
            assert allocation[c][k]["signature"]==allocation[c]["base"]["signature"]
    for name,data in (("turning-costs",{"479":water}),("combination-inputs",allocation)):
        fp=READ/(name+".json")
        if fp.exists():assert load(fp)==data
        else:fp.write_text(json.dumps(data,allow_nan=False))
    save("hairpin-inputs.json",dict(paths=manifests,allocation=allocation,water=water,salt=salt,
         cells=16,screen=SCREEN,transfer=TRANSFER,coefficient_file=sha(HERE/"hairpin-scale.json")))


def ready(c,arm):
    data=load(HERE/"hairpin-inputs.json")
    assert data["coefficient_file"]==sha(HERE/"hairpin-scale.json")
    water,salt=coefficients()
    assert water==data["water"]==load(READ/"turning-costs.json")["479"]
    assert salt==data["salt"] and data["allocation"]==load(READ/"combination-inputs.json")
    assert sha(READ/(c+"-path-proof.json"))==data["paths"][c]
    if c in TRANSFER:
        table=load(HERE/"hairpin-admitted.json")
        assert table[arm]["admitted"] and table[arm]["initial"]==list(SCREEN)
    else:assert c in SCREEN
    return salt


def simulate(c,arm):
    assert arm in ARMS
    salt=ready(c,arm)
    label=c+"-"+arm
    start,end=clock(c)
    samples=points()
    clip=load(READ/(c+"-path-proof.json"))["positions_ft"]["CSE"]
    points_ft=[(ch,x/FT) for key,ch,x in samples]+[clip]
    underlying=operate.simulate
    driver=combos.breach.qd
    transit=driver.run
    state=[]
    extra={}
    receipt=dict(inputs=sha(HERE/"hairpin-inputs.json"),samples=samples)

    def watch(op,hyd,specs,first,watch=None,points=False):
        assert points and watch is not None and op.dt==300
        def observe(i,w):
            watch(i,w)
            if w.time>start and (w.time-start)%900==0:
                state.append([w.time,*[w.at(*pos)[0] for pos in points_ft]])
        return underlying(op,hyd,specs,first,watch=observe,points=points)

    def forward(*args,**kwargs):
        if len(args)<6 or not args[5] or isinstance(args[0],(str,Path)):
            return transit(*args,**kwargs)
        assert "ec" not in extra
        g=args[2]
        j=g.channel_ids.index(479)
        tr=kwargs["start"]
        nets=[g.net]
        if tr.net is not g.net:
            nets.append(tr.net)
        assert g.t0+args[3]*g.dt==start
        for net in nets:
            assert net.n[j]==16 and np.sum(net.face_channel==j)==15
            np.testing.assert_allclose(net.dispersion[j],salt["original"],rtol=1.e-8)
            net.dispersion[j]=salt[arm]
        receipt.update(transport_start=start,initial_mass=tr.mass(),cells=int(g.net.n[j]),
                       dispersion_m=float(tr.net.dispersion[j]),exact_water_required=arm in ARMS[2:])
        now=[(key,g.channel_ids.index(ch),x) for key,ch,x in samples]
        rr,y,tr,b=transit(*args[:5],[*args[5],*now],*args[6:],**kwargs)
        extra["ec"]=y[:,-len(now):].copy()
        return rr,y[:,:-len(now)],tr,b

    with (patch.object(combos,"OPTIONS",CONFIG),patch.object(combos,"HERE",READ),
          patch.object(operate,"simulate",watch),patch.object(driver,"run",forward)):
        combos.trial(c,arm)
    trace=load(HERE/(label+"-trace.json"))
    assert trace["changes"]==0 and trace["prescribed_equal"] and not trace["storage"]
    meta=load(MC/(label+".json"))
    residual=abs(trace["transfer"]["unaccounted"])/trace["transfer"]["mass_start"]
    assert residual<1.e-6 and meta["minimum"]>=0 and max(meta["residual"],meta["water_continuity"])<1.e-6
    x=np.asarray(state)
    np.testing.assert_array_equal(x[:,0],np.arange(start+900,end+1,900))
    with (np.load(MC/(label+".npz")) as z,np.load(MC/(c+"-base.npz")) as base,
          np.load(WORK/(c+"-base-frozen.npz")) as old):
        np.testing.assert_array_equal(x[:,0],z["t"])
        np.testing.assert_array_equal(z["t"],base["t"])
        np.testing.assert_array_equal(old["t"],z["t"])
        if arm in ARMS[2:]:
            for item in ("ends","volume"):
                np.testing.assert_array_equal(z[item],base[item])
            np.testing.assert_array_equal(x[:,1:],old["own"])
            prior=load(MC/(c+"-base.json"))
            np.testing.assert_allclose(meta["budget"]["mass_start"],prior["budget"]["mass_start"],atol=1.e-6,rtol=0)
        extra.update(own=x[:,1:],t=z["t"])
    assert np.isfinite(x).all() and np.isfinite(extra["ec"]).all()
    assert extra["ec"].min()>=0 and extra["ec"].shape==(len(x),len(samples))
    path=WORK/(label+"-frozen.npz")
    np.savez_compressed(path,**extra)
    receipt.update(western_hash=sha(path),network_hash=sha(MC/(label+".npz")),
                   mass_residual=meta["residual"],pretransfer=residual,minimum=meta["minimum"],
                   water_residual=meta["water_continuity"],pressure=trace)
    (READ/(label+".json")).write_text(json.dumps(receipt,allow_nan=False,default=lambda v:v.item()))
    print(label,receipt["dispersion_m"],receipt["water_residual"],receipt["mass_residual"],flush=True)


if __name__=="__main__":
    if sys.argv[1]=="prepare":
        setup()
    else:
        for a in sys.argv[2:]:
            simulate(sys.argv[1],a)
