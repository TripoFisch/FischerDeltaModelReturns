"""Drive the unchanged solver on a shorter and a longer domain. Compare actual day files."""
from contextlib import closing
import json
from pathlib import Path
import sys
import time
import traceback
import numpy as np

import extension
from fdmr_runner import network_run, cycle_fields
from fdmr_store import Store


def install_hold():
    import inspect
    module = network_run.open_network
    source = inspect.getsource(module.drive)
    old = "rows = rows + [(int(times[-1]), last_v)]"
    new = """if now - last_t > GAP_S[quantity]:
                raise ValueError(f"{src['site']}: last flow is too old to hold")
            rows = rows + [(t, last_v) for t in range(max(last_t, now), int(times[-1]), 86400) if t>last_t]
            rows.append((int(times[-1]), last_v))"""
    assert source.count(old)==1
    local = dict(vars(module))
    exec(compile(source.replace(old,new),module.__file__,"exec"),local)
    module.drive = local["drive"]


def candidate():
    install_hold()
    # Source instrumentation in memory. No runtime file in the experiment is replaced.
    text = Path(network_run.__file__).read_text()
    first = text.index("    fsrc, fq = sea_forecast(sea)")
    last = text.index("    start = (now - DAYS_BACK",first)
    text = text[:first]+"""    end, planned, extended_notes = extension.window(
        [j['stage'] for j in cfg['junctions'] if 'stage' in j],store_series(store),now,
        harmonic=region_dir.name in ('rhine-meuse','venice-lagoon'))
"""+text[last:]
    text = text.replace("    series = store_series(store)\n    clock", "    series = planned\n    clock")
    text = text.replace("    seconds = time.monotonic() - clock",
                        "    d.notes.extend(extended_notes)\n    seconds = time.monotonic() - clock")
    assert text.count('series = planned')==1
    local = dict(vars(network_run), extension=extension)
    exec(compile(text,network_run.__file__,"exec"),local)
    return local["run"]


def outcome(run, region, store, folder):
    folder.mkdir()
    start = time.monotonic()
    p = run(region, store, folder)
    info = json.loads((p/"reach.json").read_bytes())
    total = time.monotonic()-start
    data = {}
    for kind,names in [("flow",["flow_down","flow_up","area","level"]),("quality",["depth","salinity"])]:
        names = [n for n in names if n in info["fields"]+info["quality_fields"]]
        origin,step,values = cycle_fields.read_days(p,"tidal",info["time"]["days"],names,kind)
        if not data:
            first, dt = origin, step
        assert origin==first and step==dt==900 and set(values)==set(names)
        data.update(values)
    frames = {len(v) for v in data.values()}
    assert len(frames)==1
    last = first + (frames.pop()-1)*dt
    return dict(wall=total,solver=info["run"]["seconds"],first=first,last=last,
                now=info["now"],steps=info["run"]["steps"],gates=info["run"]["barrier_closings"],
                fields=data, notes=[x["how"] for x in info["assumptions"] if "fitted local" in x["how"]])


def compare(a,b):
    x,y = a.pop("fields"),b.pop("fields")
    assert a["first"]==b["first"] and a["now"]==b["now"] and x.keys()==y.keys()
    checks = {}
    for k,v in y.items():
        u = x[k]
        if len(v)<len(u) or u.shape[1:]!=v.shape[1:]:
            raise ValueError("Truncated field")
        prefix = v[:len(u)]
        delta = np.abs(prefix-u)
        bad = ~np.isfinite(v)
        if k in ("area","depth","salinity"):
            bad |= v < -1e-6
        checks[k] = dict(invalid=int(bad.sum()),common=int(u.size),
                         changed=int(np.sum(~np.isclose(prefix,u,atol=1e-4,rtol=1e-4))),
                         maxChange=float(np.nanmax(delta)),min=float(np.nanmin(v)),max=float(np.nanmax(v)),
                         oldMin=float(np.nanmin(u)),oldMax=float(np.nanmax(u)))
    return dict(original=a,extended=b,checks=checks)


def main(trial, name, folder):
    region = Path(__file__).resolve().parents[3]/"regions"/name
    dest = trial/folder/name
    dest.mkdir(parents=True)
    result = {}
    try:
        with closing(Store(trial/"fdmr.sqlite")) as store:
            a = outcome(network_run.run,region,store,dest/"control")
            b = outcome(candidate(),region,store,dest/"candidate")
        result = compare(a,b)
    except Exception as exc:
        result["failure"] = str(exc)[:400]
        traceback.print_exc()
    (dest/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    if "failure" in result:
        raise RuntimeError(result["failure"])
    print(name,b["now"],b["last"],round(b["wall"],2),{k:(r["changed"],r["invalid"]) for k,r in result["checks"].items()})


if __name__=="__main__":
    main(Path(sys.argv[1]),*sys.argv[2:])
