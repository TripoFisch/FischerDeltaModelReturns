"""Rebuild the 1986 New Hope projection on the previous observations only."""

from datetime import datetime
from functools import lru_cache
import json, hashlib, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
GEO = HERE.parent / "hope216_geometry_20261230"
EVENT = HERE.parent / "new_hope_events_20261230"
SOURCES = (
    HERE.parent / "delta_flood_front_20261230",
    HERE.parent / "new_hope_outlet_20261230",
)
ROOT = HERE.parents[2]
assert __debug__ and len(sys.argv) == 3
DEM, ARCHIVE = [Path(q).resolve() for q in sys.argv[1:]]
assert all(q.is_dir() and not q.is_relative_to(ROOT) for q in (DEM, ARCHIVE))
DRY = ("1985-09-26", "1985-11-06")
FLOOD = ("1986-03-14", "1986-03-21", "1986-04-06", "1986-04-22", "1986-05-08")
FIXED = 300.0 * 0.3048**3


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def emit(value, key):
    dest = HERE / (key + ".json")
    body = json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if dest.exists():
        assert dest.read_text() == body
    else:
        with dest.open("x") as f:
            f.write(body)


def pins():
    checks = read(GEO / "checks.json")
    for key in ["plans", "scripts", "results"]:
        for f, h in checks[key].items():
            assert sha(GEO / f) == h
    assert sha(EVENT / "verification.json") == checks["event_receipt"]
    for key in ("scripts", "results"):
        for f, h in read(EVENT / "verification.json")[key].items():
            assert sha(EVENT / f) == h
    return dict(
        terrain=sha(GEO / "checks.json"),
        event=sha(EVENT / "verification.json"),
        raw_catalog=sha(ARCHIVE / "catalog.json"),
        water=sha(GEO / "balanced.json"),
        inputs={p.name: {k.name: sha(k) for k in p.glob("*.py")} for p in SOURCES},
    )


INITIAL = pins()
sys.path.insert(0, str(GEO))
from transfer216 import pixels, geometry_only
from balance216 import operators
from margin import BOX_ALL
from district import landsat
from fields import geometry
from frame import tile, imagery
from forward import fit


def records():
    data = read(EVENT / "imagery.json")
    assert data["catalog_sha256"] == INITIAL["raw_catalog"]
    files = {
        v["acquisition"][:10]: v
        for v in data["scenes"]
        if v["acquisition"][:10] in FLOOD
    }
    files.update(
        {
            v["acquisition"][:10]: v
            for v in read(EVENT / "baseline.json")["earlier"]
            if v["acquisition"][:10] in DRY
        }
    )
    assert set(files) == set(DRY + FLOOD)
    return files


@lru_cache(maxsize=4)
def label(d):
    assert d in FLOOD[:-1]
    item = records()[d]
    source = next(v for v in imagery.scenes if v["id"] == item["item"])
    identity, obs = imagery.labels(source)
    assert all(identity[k] == item[k] for k in ("sha256", "acquisition"))
    return obs[0]


@lru_cache(maxsize=7)
def scene(d):
    return landsat(d, records()[d], BOX_ALL)


def grid():
    district, profiles, curves = geometry_only()
    u, v, use, fold, groups = pixels(district)
    groups["far"] &= groups["fringe"]
    dry = use.copy()
    for d in DRY:
        clear, wet = scene(d)
        dry &= clear & ~wet
    return use, fold, groups, dry, operators(u, v), profiles["mapped"], curves["mapped"]


def hydrology(curve):
    bed = geometry()[1][0]
    clocks = {k: datetime.fromisoformat(v["acquisition"]) for k, v in records().items()}
    steps = read(GEO / "balanced.json")["steps"]
    assert len(steps) == 12
    distinct = set()
    rows = []
    for step in steps:
        first, issue, target = [step[k] for k in ("earlier", "issue", "target")]
        k = FLOOD.index(first)
        assert FLOOD[k : k + 3] == (first, issue, target)
        phase = step["training"]
        rate = step["rate"]
        assert rate in ("jones", "volume") and phase in (0, 1)
        distinct.add((target, rate, phase))
        # Fit only each pair of preceding observations on the original spatial half.
        y = [np.where(tile == phase, label(d), -1) for d in (first, issue)]
        h0, h1, _ = fit(bed, *y, phase)
        duration = (clocks[issue] - clocks[first]).total_seconds()
        lead = (clocks[target] - clocks[issue]).total_seconds()
        assert duration > 0 and lead > 0 and lead == step["lead_s"]
        v0, v1 = [sum(curve.volumes(h)) for h in (h0, h1)]
        q = FIXED if rate == "jones" else max(0.0, (v0 - v1) / duration)
        remaining = max(0.0, v1 - q * lead)
        head = curve.level(remaining)
        residual = abs(sum(curve.volumes(head)) - remaining)
        old = step["models"]["mapped"]
        assert h1 == step["initial_m"] and q == old["rate_m3s"] and head == old["h"]
        assert (
            v0 == old["earlier_m3"]
            and v1 == old["initial_m3"]
            and remaining == old["remaining_m3"]
        )
        assert residual == old["error_m3"] and residual < 1.0e-4
        rows.append(
            dict(
                issue=issue,
                first=first,
                target=target,
                training=phase,
                rate=rate,
                lead_s=lead,
                h=head,
                initial_m3=v1,
                remaining_m3=remaining,
                removed_m3=min(v1, q * lead),
                change_m3s=q,
                residual_m3=residual,
            )
        )
    assert len(distinct) == 12
    return rows


def counter(chosen, truth, proposal, groups, table):
    for part, mask in groups.items():
        scope = chosen & mask
        obs = truth[scope]
        v = proposal[scope]
        pred = v > 0.5
        result = table.setdefault(
            part, dict(n=0, wrong=0, false=0, missed=0, square=0.0)
        )
        result["n"] += obs.size
        result["false"] += int((pred & ~obs).sum())
        result["missed"] += int((~pred & obs).sum())
        result["wrong"] += int((pred != obs).sum())
        result["square"] += float(np.sum((v.astype(float) - obs) ** 2))
        assert result["wrong"] == result["false"] + result["missed"]
    return table


def rebuild(method=None):
    use, fold, groups, dry, project, profile, curve = grid()
    steps = hydrology(curve)
    refs = read(GEO / "balanced.json")["scores"]
    scores = {}
    diagnoses = []
    for s in steps:
        base, _ = project(profile, s["h"])
        issue = s["issue"]
        ok, water = scene(issue)
        target = s["target"]
        # Compute all candidates from the earlier footprint before scoring the target.
        models = {}
        for key, a in base.items():
            assert a.shape == fold.shape
            trial = dict(mapped=a)
            if method is not None:
                full = np.zeros(use.shape, float)
                full[use] = a
                proposed, evidence = method(full, use, ok & dry, water, s)
                diagnoses.append(
                    dict(
                        rate=s["rate"],
                        training=s["training"],
                        issue=issue,
                        target=target,
                        operator=key,
                        **evidence,
                    )
                )
                assert "mapped" not in proposed
                for k, m in proposed.items():
                    assert (
                        m.shape == use.shape
                        and np.all(np.isfinite(m))
                        and m.min() >= 0.0
                        and m.max() <= 1.0
                    )
                    trial[k] = m[use]
            models[key] = trial
        clear, truth = scene(target)
        truth = truth[use]
        scored = (clear & dry)[use] & (fold != s["training"])
        row = scores.setdefault(s["rate"], {}).setdefault(target, {})
        for key, methods in models.items():
            tables = row.setdefault(key, {})
            for name, a in methods.items():
                here = counter(scored, truth, a, groups, tables.setdefault(name, {}))
                assert here["total"]["n"] == here["core"]["n"] + here["fringe"]["n"]
    for mode, history in scores.items():
        for day, operators0 in history.items():
            for k, r in operators0.items():
                assert r["mapped"] == refs[mode][day]["mapped"][k]
                for m, v in r.items():
                    for zone in groups:
                        assert v[zone]["n"] == r["mapped"][zone]["n"]
    assert pins() == INITIAL
    return dict(
        receipts=INITIAL,
        steps=steps,
        methods=diagnoses,
        scores=scores,
        observed={d: records()[d]["sha256"] for d in DRY + FLOOD},
        available=int(use.sum()),
        normally_dry=int(dry.sum()),
        surface_m2=900,
    )


if __name__ == "__main__":
    points = rebuild()
    for mode, days in points["scores"].items():
        print(
            mode,
            [
                (d, k, v["mapped"]["total"]["wrong"], v["mapped"]["total"]["n"])
                for d, r in days.items()
                for k, v in r.items()
            ],
        )
    emit(points, "baseline")
