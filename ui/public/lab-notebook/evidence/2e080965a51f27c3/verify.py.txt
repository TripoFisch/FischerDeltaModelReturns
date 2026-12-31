"""Pre-register all algorithms, then compare on untouched and partly exposed years."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys

import floods as f
import lateral
import screen

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
FILES = {
    "cache_archive": ["requests.json", "acquire.py", "floods.py", "early.json"],
    "cache_passage": ["routing.py"],
    "cache_geometry": ["surveys.json", "geometry.json", "shape.py"],
    "cache_flood": ["waves.py", "screen.py"],
    "cache_lateral": ["lateral.py", "areas.json"],
    "cache_verify": ["verify.py"],
}


def manifest():
    def digest(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()
    return {str(p.relative_to(ROOT)): digest(p) for key, names in FILES.items()
            for name in ["plan.md", *names]
            for p in [HERE.parent/(key+"_20261231")/name]}


def restrict(runs):
    end = f.start(2022)
    return {m: [(date, pair) for date, pair in rows if datetime.fromisoformat(date).timestamp()+72*3600 <= end]
            for m, rows in runs.items()}


def compare(runs, geometry, label, extra):
    geo = screen.screen(runs, geometry, label)
    water = lateral.screen_water(runs, geometry, label, extra)
    for key, scores in geo.items():
        if key.endswith("_events"):
            for host, adjusted in zip(scores, water[key], strict=True):
                if host["date"] != adjusted["date"]:
                    raise ValueError("Storm date mismatch")
                for ref in ("cascade", "shelf"):
                    if host["methods"][ref] != adjusted["methods"][ref]:
                        # The physical shelf includes additional source diagnostics.
                        if any(host["methods"][ref][k] != v for k, v in adjusted["methods"][ref].items()):
                            raise ValueError("Event control mismatch")
                host["methods"].update({k:v for k,v in adjusted["methods"].items() if "_" in k})
            continue
        for ref in ("fixed", "cascade", "shelf", "store", "hold"):
            if scores and any(scores[ref][k] != v for k,v in water[key][ref].items()):
                raise ValueError("Baseline score mismatch")
        scores.update({k:v for k,v in water[key].items() if "_" in k})
    return geo


def study(private):
    if json.loads((HERE/"registered.json").read_bytes()) != manifest():
        raise ValueError("Registration changed")
    if json.loads((HERE.parent/"cache_archive_20261231/requests.json").read_bytes()) != json.loads(
            (private/"records/requests.json").read_bytes()):
        raise ValueError("Archive receipt changed")
    _, geometry, extra = lateral.settings(HERE.parent/"cache_lateral_20261231/areas.json")
    runs, receipt = screen.archive(private/"records", "late", None)
    baseline = f.study(private/"records", "late")
    if receipt["selection"] != baseline["selection"] or receipt["coverage"] != baseline["coverage"]:
        raise ValueError("Selection changed")
    later = compare(runs, geometry, "late", extra)
    for m, freq in ((1, "hourly"), (4, "native")):
        for name, x in baseline[freq]["scores"].items():
            if later[f"late_32_{m}"][name] != x:
                raise ValueError("Original timing or flow score changed")
    limited = compare(restrict(runs), geometry, "restricted", extra)
    # No duplicate event details for the subset of the same later storms.
    return dict(receipt=receipt, **later, **{k:v for k,v in limited.items() if not k.endswith("_events")})


if __name__ == "__main__":
    if sys.argv[1:] == ["--register"]:
        f.write(HERE/"registered.json", manifest())
    else:
        target = Path(sys.argv[2])
        if target.exists():
            raise FileExistsError("Verification output already exists")
        f.write(target, study(Path(sys.argv[1])))
