"""Exercise the complete private model-version publisher and its disposable ledger."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import shutil
import tempfile
import time

import numpy as np

from fdmr_runner import canals, ledger, native, publish
from fdmr_runner.region import load_region
from fdmr_runner.native import Cycle
from fdmr_runner.native.reach import Reach
from fdmr_plugins import canal

from canal_replay import FIELDS, T, pumping, series, evaluate, changes
from support import BEGIN, END, decode, digest, need, save


def read(p):
    return json.loads(p.read_bytes())


def snapshot(cycle, temporary):
    """Use real copies so no scratch publication can overwrite an archived file."""
    source = cycle/"versions/ours"
    root = temporary/"baseline"
    shutil.copytree(cycle,root,ignore=shutil.ignore_patterns("versions"))
    index = read(root/"index.json")
    index.pop("versions")
    index["publication_token"] = "disposable-rehearsal"
    donor = temporary/"supply"
    (donor/"geometry").mkdir(parents=True)
    shutil.copyfile(source/"geometry/delta.json",donor/"geometry/delta.json")
    shutil.copytree(source/"delta",donor/"delta")
    reach = dict(Cycle(source).reaches["delta"].entry)
    chosen = reach.pop("maths")
    reach["maths_chosen"] = {k:chosen[k]["name"] for k in ("flow","salinity","temperature","sediment")
                              if k in chosen}
    save(donor/"reach.json",reach)
    return root,index,donor


def receipt(db, folder, variant, store, region):
    """Only inspect and exercise the disposable history database."""
    where = folder.parent/"test-only.sqlite"
    counts = db.execute("SELECT p.kind, r.reach, count(*) FROM predictions p JOIN points r ON r.id=p.point "
                       "GROUP BY p.kind, r.reach ORDER BY p.kind, r.reach").fetchall()
    origins = {k:ledger._made(m) for k,m in db.execute("SELECT kind,made FROM cycles")}
    need(set(origins)=={"live","live:ours"}, "missing variant history")
    def source(doc):
        return next(r for r in doc["reaches"] if r["id"]=="canals").get("canal_source")
    need(source(origins["live"]) is None and source(origins["live:ours"])==source(variant.index)
         and source(variant.index) is not None,"source missing in ledger")
    need(not db.execute("SELECT * FROM publication_receipts").fetchall(),"false receipt")
    # Simulate activation with deliberately wrong and correct tokens on the disposable DB.
    ledger.mark_published(where,dict(variant.index,publication_token="wrong-token"),BEGIN+1)
    need(not db.execute("SELECT * FROM publication_receipts").fetchall(),"wrong token")
    ledger.mark_published(where,variant.index,BEGIN+2)
    issued = db.execute("SELECT kind FROM publication_receipts ORDER BY kind").fetchall()
    need(issued==[("live",),("live:ours",)],"activation guard")
    alternative = dict(variant.index,publication_token="replacement")
    recorded = ledger.record(db,region,folder/"versions/ours",alternative,store,kind="live:ours",every_s=0)
    need(recorded==0,"published variant changed")
    return dict(private_simulation=True, scopes=counts, wrong_token_receipts=0,
                matched_token_receipts=len(issued), rewritten=recorded,
                variant_canal_predictions=sum(n for kind,k,n in counts if k=="canals" and kind=="live:ours"))


def pool_difference(upstream):
    """Compare storage concentration with the existing proxy at that same intake."""
    intake = next(e for e in upstream.geometry["exports"] if "pool" in e)
    row, neighbours = canals._intake(upstream.geometry,intake["name"])
    values = {k:[] for k in FIELDS}
    for (kind,date),day in sorted(upstream.days.items()):
        if kind!="nodes":
            continue
        times = np.asarray(day.layout.times)
        selected = (times>BEGIN)&(times<=END)
        if not selected.any():
            continue
        raw = day.path.read_bytes()
        channels = decode(upstream.days["quality",date],selected,FIELDS)
        for k in FIELDS:
            col = day.layout.column(k)
            pool = col.decode(day.layout.raw(raw,col)[selected,0,row]).astype(float)
            proxy = channels[k][:,0,neighbours].astype(float).mean(axis=1)
            values[k].append(np.column_stack((pool,proxy)))
    results = {}
    for k,rows in values.items():
        x,y = np.concatenate(rows).T
        results[k]=changes(x,y,np.ones(len(x),bool))
    return dict(intake=intake["name"],pool=intake["pool"],channels=len(neighbours),
                comparison="pool minus connected channel mean",fields=results)


def check_history(region,network,checked,plain):
    """Reject a manufactured value before the earliest possible departure."""
    geom, members, area = canal.geometry(canals.load(region),read(region/"canals.json"))
    labels = [s["export"] for s in geom["inlets"]]
    t,q,_ = pumping(network,labels)
    at = np.searchsorted(t,T)
    raw = series(plain,"quality",FIELDS)
    trial = series(checked,"quality",FIELDS)
    support = np.zeros_like(trial["ec"],bool)
    for j,positions in enumerate(members):
        moved = np.cumsum(q[1:,j]*np.diff(t))[at-1]
        volume = np.array([geom["elements"][i]["end_m"] for i in positions])*area[positions]
        midpoints = volume.cumsum()-volume*.5
        support[:,positions] = moved[:,None]>=midpoints
    diagnostics = {}
    for key in FIELDS:
        np.testing.assert_array_equal(np.isfinite(trial[key]),support)
        # Quantization changes a little when unsupported startup values are removed.
        diagnostics[key]=changes(trial[key],raw[key],support)
        max_error = []
        for (group,date),day in checked.days.items():
            if group!="quality":
                continue
            frames = np.asarray(day.layout.times)
            selected = (frames>BEGIN)&(frames<=END)
            if not selected.any():
                continue
            cols = [r.days[group,date].layout.column(key) for r in (checked,plain)]
            allowed = sum(abs(col.scale)*.5 for col in cols if col.quantized)
            idx = np.searchsorted(T, frames[selected])
            a,b = trial[key][idx],raw[key][idx]
            present = support[idx]
            err = abs(a[present]-b[present])
            bound = allowed + 2.*np.finfo(np.float32).eps*np.maximum(1.,abs(b[present]))
            need(np.all(err<=bound),"unsupported numerical change")
            max_error.append(float(err.max(initial=0.)))
    return dict(slots=support.size, unsupported=int((~support).sum()), roundoff=diagnostics)


def rehearse(region,cycle,store_file,output):
    initial = Cycle(cycle)
    source = Cycle(cycle/"versions/ours")
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        scratch = Path(scratch)
        root,index,donor = snapshot(cycle,scratch)
        shutil.copyfile(store_file,scratch/"observations.sqlite")
        history = scratch/"test-only.sqlite"
        region_info = load_region(region)
        errors = []
        with closing(publish.Store(scratch/"observations.sqlite")) as store:
            start = time.perf_counter()
            publish.publish_versions(region_info,region,root,index,{"ours":[donor]},store,errors,history)
            seconds = time.perf_counter()-start
            need(not errors,str(errors))
            publish._write(root/"index.json",index)
            final = scratch/"native"
            native.stage(root,final,link_unchanged=True)
            default = Cycle(final)
            variant = Cycle(final/"versions/ours")
            with closing(ledger.connect(history)) as db:
                receipts = receipt(db,final,variant,store,region)
        # The reference files must be unchanged, including all dates before the issue.
        for original,current in ((initial,default),(source,variant)):
            for name,r in original.reaches.items():
                if original is source and name=="canals":
                    continue
                for key,day in r.days.items():
                    other = current.reaches[name].days[key]
                    need(digest(day.path.read_bytes())==digest(other.path.read_bytes()),"unrelated field changed")
        versions = variant.index["versions"]["list"]
        need(all(set(x["own"])=={"delta","canals"} for x in versions), "wrong ownership")
        need(variant.index["status"]=="ok", "private cycle degraded")
        test = variant.reaches["canals"]
        network = variant.reaches["delta"]
        need(test.entry["canal_source"]["geometry_sha256"]==network.geometry_sha256,"donor geometry")
        prior = evaluate(region,source,initial,test)
        # The ordinary replay is a control only and uses only these same inputs.
        start = time.perf_counter()
        simple = canals.publish(region,donor,scratch/"ordinary")
        plain_seconds = time.perf_counter()-start
        plain = Reach(simple,source.index,read(simple/"reach.json"))
        coverage = check_history(region,network,test,plain)
        dock = read(Path(__file__).with_name("replay.json"))["sturgeon"]
        need(dock["dates"]==prior["dates"],"different donor input")
        record = dict(synthetic_activation=True,default_and_other_fields_unchanged=True,
                ownership={s["id"]:s["own"] for s in versions},receipt=receipts,
                source=test.entry["canal_source"],coverage=coverage,pool=pool_difference(network),
                unsupported_fields=prior["missing"],outlets=prior["outlets"],
                native_start=test.entry["time"]["start"],
                package_s=seconds,ordinary_canal_only_s=plain_seconds)
        save(output,record)
        print(json.dumps({k:v for k,v in record.items() if k not in ("source","outlets")},indent=1))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("region","cycle","store","new_report"):
        p.add_argument(k,type=Path)
    a=p.parse_args()
    rehearse(a.region,a.cycle,a.store,a.new_report)
