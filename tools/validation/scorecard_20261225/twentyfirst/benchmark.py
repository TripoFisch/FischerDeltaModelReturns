"""Audit both branch flows, daily split, total flow, gauge heights and survey areas."""

import json
from hashlib import sha256
from pathlib import Path
import sys

import flood
from fetch import BLOCKS, urls
from fdmr_plugins import open_network as op
from replay import DAY, december, pool, readout, run, season, stamp
from sections import ARMS, DATA, MORGAN, REGION, WAX, anchors, check_areas, network

HERE = Path(__file__).resolve().parent
TRIALS = {"control": (None, False), "candidate": ("cut", True)}


def evaluate(inputs, targets, power, steady, early=False):
    windows = {}
    diagnostics = {}
    for key, x in inputs.items():
        if early:
            x = (*x[:4], stamp(key) + 2 * DAY, stamp(key) + 9 * DAY)
        w, info = run(x, network(targets, power), steady)
        diagnostics[key] = info
        if w:
            windows[key] = w
            diagnostics[key]["scores"] = readout(w)
    return dict(pooled=pool(windows), windows=diagnostics)


def groups(folder, archive, targets):
    tests = {
        "later": {
            str(day): season(folder, str(day))
            for day in BLOCKS
            if day.year in (2025, 2026)
        },
        "december": {
            day: december(archive, day)
            for day in ("2026-12-05", "2026-12-12", "2026-12-19")
        },
    }
    return {
        group: {key: evaluate(data, targets, *trial) for key, trial in TRIALS.items()}
        for group, data in tests.items()
    }


def survey(folder, targets):
    results = {}
    for label, recent in [("test", False), ("recent", True)]:
        results[label] = {
            key: check_areas(folder, network(targets, kind), recent)
            for key, (kind, _) in TRIALS.items()
        }
    results["test"]["rejected_pair"] = check_areas(
        folder, network(targets, 1, paired=True)
    )
    return results


def screen(folder, targets):
    inputs = {str(day): season(folder, str(day)) for day in BLOCKS if day.year == 2024}
    results = {}
    for steady in (False, True):
        for kind in (None, 2, 1, 0.5, 0.25, "cut"):
            key = f"{kind}-" + ("steady" if steady else "rest")
            results[key] = {}
            for label, early in [("standard", False), ("early", True)]:
                if early and not steady and kind not in (None, "cut"):
                    continue
                scores = evaluate(inputs, targets, kind, steady, early)
                results[key][label] = scores["pooled"]
    return results


def full_run(archive, targets):
    """Repeat the two weeks in one pass with the publisher's actual run-in."""
    x = december(archive, "2026-12-12")
    inputs = (*x[:3], stamp("2026-12-05"), x[4], stamp("2026-12-26"))
    return {
        k: evaluate({"continuous": inputs}, targets, *trial)
        for k, trial in TRIALS.items()
    }


def digests(folder, archive):
    def digest(path):
        return sha256(path.read_bytes()).hexdigest()

    previous = json.loads((HERE.parent / "twentieth/results.json").read_bytes())
    if digest(archive) != previous["inputs"]["gauge.zip"]:
        raise ValueError("wrong December gauge archive")
    files = {f"inputs/{name}.json": folder / f"{name}.json" for name, _ in urls()}
    for sid in ARMS:
        for key in ("usgs/", "more/section", "third/gauge"):
            rel = f"{key}{sid}.json"
            files[rel] = DATA / rel
    return {k: digest(p) for k, p in files.items()} | {"gauge.zip": digest(archive)}


def require(value, message):
    if not value:
        raise ValueError(message)


def verify(results):
    for key in ("later", "december", "continuous"):
        base, trial = [results[key][k] for k in TRIALS]
        kept = []
        for day, left in base["windows"].items():
            right = trial["windows"][day]
            if "excluded" in left:
                require(left == right and key == "later", day)
                continue
            kept.append(day)
            for name, value in left["scores"].items():
                other = right["scores"][name]
                require(
                    value["n"] == other["n"] and value["observed"] == other["observed"],
                    day,
                )
            require(max(left["max_residual"], right["max_residual"]) < 1e-4, day)
        a, b = base["pooled"], trial["pooled"]
        if key == "later":
            require(
                len(kept) >= 4 and {"04", "10"} <= {s[5:7] for s in kept},
                "seasonal coverage",
            )
            for level in ("wax_m", "morgan_m"):
                require(b[level]["rmse"] <= a[level]["rmse"] + 0.05, level)
        for name in ("wax", "morgan", "share_pp"):
            require(b[name]["rmse"] < a[name]["rmse"], key + " " + name)
        require(b["total"]["rmse"] <= a["total"]["rmse"] * 1.05, key + " total")
    for key in ("test", "recent"):
        data = results["survey"][key]
        require(
            data["candidate"][WAX]["area_rmse_m2"]
            < data["control"][WAX]["area_rmse_m2"],
            key,
        )
        require(data["candidate"][MORGAN] == data["control"][MORGAN], key)
    case = results["flood"]
    require(
        case["candidate"]["may"]["share_pp"]["rmse"]
        <= case["control"]["may"]["share_pp"]["rmse"],
        "May",
    )
    require(
        max(case["maximum_absolute_change"].values()) < 1e-6, "Mississippi main stem"
    )


def benchmark(folder, archive):
    hashes = digests(folder, archive)
    targets = anchors(folder)
    candidate = network(targets, "cut")
    cfg, built = op.load(REGION, "tidal")
    require(
        built == candidate and cfg["network"]["steady_from"] == "simmesport",
        "regional files",
    )
    old = network(targets, None)
    for s in cfg["stations"]:
        for fn in (op.place, op.place_along):
            require(
                fn(old["channels"], s) == fn(built["channels"], s), "changed station"
            )
    results = dict(inputs=hashes, anchors=targets, survey=survey(folder, targets))
    results["screen"] = screen(folder, targets)
    print("2024 screening complete", flush=True)
    results.update(groups(folder, archive, targets))
    results["continuous"] = full_run(archive, targets)
    print("Seasonal and December checks complete", flush=True)
    results["flood"] = flood.compare(
        flood.stress(old, False), flood.stress(candidate, True)
    )
    return results


if __name__ == "__main__":
    folder, archive, destination = map(Path, sys.argv[1:])
    results = benchmark(folder, archive)
    destination.write_text(
        json.dumps(results, allow_nan=False, indent=2) + "\n",
        encoding="utf8",
        newline="\n",
    )
    verify(results)
    print("All promotion checks passed")
