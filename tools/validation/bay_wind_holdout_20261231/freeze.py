"""Seal the exact planned issue. Never regenerate this issued receipt after time has passed."""
import argparse
from pathlib import Path
import time

import numpy as np

from build import BASE, Cycle, LABELS, TIMES
from observe import digest, save, require, check_archive
from score import ANCHOR, END, read, BUOYS
from trace_wind import carrier

HERE = Path(__file__).resolve().parent


def bundle(files):
    return {name:digest(f.read_bytes()) for name, f in sorted(files.items())}


def material(cycle, wcofs, gfs, observations, trial):
    """Use logical paths to avoid encoding anything host-specific in the evidence."""
    c = Cycle(cycle/"versions/ours")
    atmosphere = read(gfs/"wind.json")
    native = read(wcofs/"native-wind.json")
    prior, sites = check_archive(observations)
    stored = read(trial/"station-forecast.json")
    study = read(trial/"field-results.json")
    tracks = read(trial/"drift"/"drift.json")
    seeds = read(trial/"drift"/"seeds.json")
    require(c.index["now"]=="2026-12-31T01:15Z", "wrong archive")
    require(len(seeds)==525 and len(tracks["locations"])==4, "incomplete drift")
    require(len(list(trial.rglob("*.fdf")))==72, "incomplete vectors")
    require(stored["prior"]==digest((observations/"observed.json").read_bytes()), "prior changed")
    require(atmosphere["fields"]==digest((gfs/"wind.npz").read_bytes()), "weather changed")
    require(all(0 < p["saved_at"] < ANCHOR for p in (atmosphere,native,prior)), "late data")
    require(TIMES[0]==ANCHOR and TIMES[-1]==END and len(TIMES)==337, "clock")
    np.testing.assert_array_equal(TIMES, stored["hours"])
    for site in BUOYS:
        p = stored["points"][site]
        eligible = [t for t, row in sites[site].items() if t < ANCHOR and len(row)==3]
        require(max(eligible)==p["measured"] and sites[site][max(eligible)]==p["persistence"],
                "different persistence")
    code = {p.name:p for p in HERE.iterdir() if p.suffix in (".py",".rs")}
    code.update({"wind/"+p.name:p for p in BASE.glob("*.py")})
    for path in ("python/fdmr_runner/coast.py","python/fdmr_plugins/roms/fields.py"):
        code[path] = HERE.parents[2]/path
    native_dir = HERE.parents[2]/"python"/"fdmr_runner"/"native"
    code.update({"native/"+p.name:p for p in native_dir.glob("*.py")})
    code_hashes = bundle(code)
    require(code_hashes["capture.py"]==native["code"] and code_hashes["observe.py"]==prior["code"],
            "source collector changed")
    payload = {p.relative_to(trial).as_posix():p for p in trial.rglob("*") if p.is_file()}
    frozen = bundle(payload)
    inputs = {}
    for k in LABELS:
        r = c.reaches[k]
        require(r.geometry_sha256==study["coordinates"][k], "mesh changed")
        flow = bundle({p.name:p for p in carrier(r)})
        require(flow==tracks["flow"][k] and len(flow)==15, "carrier changed")
        source = {day.path.name:day.path for (kind,_),day in sorted(r.days.items())
                  if kind=="wind" and day.layout.times[-1]>=ANCHOR and day.layout.times[0]<=END}
        inputs[k] = dict(geometry=r.geometry_sha256, flow=flow, wind=bundle(source),
                         provider=r.entry["flow_source"], first_extension=r.entry["extension_from"])
    return dict(anchor=ANCHOR, end=END, hours=336, source_build="5cd053e6479aef86836969e7e7980d6aa7c16502",
                control_tree="c1f09914baeea091f5993dc4df705147f0934e82",
                sites_sha256=frozen["station-forecast.json"], files=frozen, code=code_hashes,
                issue=c.index["now"], inputs=inputs, wcofs_metadata=native["wcofs"],
                sfbofs_metadata=native["sfbofs"], wet_bearing=native["bearing"],
                actual_source_height=native["atmospheric_height"],
                sources={key:dict(saved_at=read(f)["saved_at"],sha256=digest(f.read_bytes()))
                         for key,f in [("gfs",gfs/"wind.json"), ("wcofs",wcofs/"native-wind.json"),
                                       ("persistence",observations/"observed.json")]})


def seal(cycle, wcofs, gfs, observations, trial, *, verify):
    details = material(cycle,wcofs,gfs,observations,trial)
    file = HERE/"weather-lock.json"
    if verify:
        frozen = read(file)
        require(frozen.pop("frozen_at") < ANCHOR and details==frozen, "lock mismatch")
    else:
        freeze = int(np.ceil(time.time()))
        require(max(v["saved_at"] for v in details["sources"].values()) <= freeze < ANCHOR,
                "too late to forecast")
        save(file, dict(**details, frozen_at=freeze))
    print(read(file)["frozen_at"], digest(file.read_bytes()), details["sites_sha256"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("cycle", "wcofs", "gfs", "first_obs", "trial"):
        p.add_argument(key, type=Path)
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    seal(args.cycle, args.wcofs, args.gfs, args.first_obs, args.trial, verify=args.verify)
