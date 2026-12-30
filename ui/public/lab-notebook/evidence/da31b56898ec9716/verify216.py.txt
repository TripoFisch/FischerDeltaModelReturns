"""Exact offline replay for the 1986 basin and the separate Twitchell field comparison."""

from pathlib import Path
from importlib.metadata import version
import hashlib, json, os, subprocess, sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "hope216_rebank_20261230"
METHODS = {
    "outlet_sources": "inventory",
    "water_balance": "budget",
    "passive_release": "gravity",
    "solar_budget": "energy",
    "inward": "return_paths",
    "outlet_laws": "flow",
    "score_exchange": "shoreline",
    "dynamic_balance": "dynamic",
    "dynamic_scores": "dynamic_shore",
    "meter_precision": "precision",
    "meter_supply": "supply",
    "shared_volume": "common_volume",
    "area_start": "area_states",
    "area_scoring": "area_scores",
    "single_origin": "single_states",
    "single_scores": "single_scores",
    "hypsometry": "hypsometry",
    "middle_states": "middle_states",
    "middle_replay": "middle_scores",
    "dry_endpoint": "depletion",
    "dry_scoring": "depletion_scores",
}
QUESTIONS = [
    "inventory",
    "budget",
    "gravity",
    "energy",
    "leak",
    "exchange",
    "closure",
    "precision",
    "supply",
    "shared",
    "inversion",
    "single",
    "hypsometry",
    "middle",
    "depletion",
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def manifest():
    previous = read(SOURCE / "checks.json")
    for key in ("plans", "scripts", "results"):
        for name, digest in previous[key].items():
            assert sha(SOURCE / name) == digest
    earlier = read(ROOT / "inventory.json")["previous"]
    for path, digest in earlier.items():
        assert sha(ROOT.parent / path) == digest
    versions = {name: version(name) for name in previous["versions"]}
    assert versions == previous["versions"]
    results = read(ROOT / "inventory.json")
    raw = dict(results["forcing_sha256"])
    raw["Twitchell"] = read(ROOT / "precision.json")["volume_source"]
    raw["Antioch"] = read(ROOT / "supply.json")["sha256"]
    info = dict(previous=earlier, versions=versions, sources=raw)
    for key, ext in [("plans", ".md"), ("results", ".json"), ("scripts", ".py")]:
        info[key] = {
            p.name: sha(p)
            for p in sorted(ROOT.glob("*" + ext))
            if p.name not in ("README.md", "checks.json")
        }
    assert {name + ".json" for name in METHODS.values()} == info["results"].keys()
    assert {name + ".py" for name in [*METHODS, "verify216"]} == info["scripts"].keys()
    assert {"outlets-" + name + ".md" for name in QUESTIONS} == info["plans"].keys()
    assert all(
        p.suffix in (".md", ".py", ".json") and p.stat().st_size < 300000
        for p in ROOT.iterdir()
    )
    return info


def crosscheck():
    def result(key):
        return read(ROOT / (key + ".json"))

    def receipt(key):
        return sha(ROOT / (key + ".json"))

    assert result("shoreline")["prediction_sha256"] == receipt("flow")
    assert result("dynamic_shore")["replay_sha256"] == receipt("dynamic")
    assert result("dynamic")["references"] == receipt("flow")
    assert result("area_scores")["states_sha256"] == receipt("area_states")
    assert result("single_scores")["estimate_sha256"] == receipt("single_states")
    assert result("middle_scores")["states_sha256"] == receipt("middle_states")
    assert result("depletion")["prior_only_source"] == receipt("area_states")
    assert result("depletion")["endpoint_source"] == receipt("middle_states")
    assert result("depletion_scores")["states_sha256"] == receipt("depletion")
    for key in ("flow", "dynamic"):
        data = result(key)
        for row in data["forecasts"]:
            record = dict(zip(data["columns"], row, strict=True))
            assert record["end_m3"] >= 0 and abs(record["residual_m3"]) < 1.0e-4
    a = result("area_scores")["scores"]["1986-04-22"]["direct_qa"]
    b = result("depletion_scores")["scores"]["1986-04-22"]["prior"]
    assert (
        a["previous"]["direct"] == b["flat"]["direct"]
        and a["fixed"]["direct"] == b["fixed"]["direct"]
    )
    assert result("precision")["volume_source"] == result("supply")["meter_pdf_sha256"]
    for row in result("hypsometry")["tests"]:
        series = row["terrain"]["remaining_m3"]
        dt = result("hypsometry")["intervals_s"]
        for i, t in enumerate(dt):
            assert abs(series[i] - series[i + 1] - t * row["witness_m3s"]) < 1.0e-5
    assert len(result("common_volume")["tests"]) == 54
    assert len(result("hypsometry")["tests"]) == 18
    assert len(result("middle_scores")["tests"]) == 15
    print("Cross-study arithmetic, receipt links and support verified")


def run():
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Use python -B verify216.py SURVEY_CACHE EVENT_CACHE")
    inputs = [Path(k).resolve() for k in sys.argv[1:]]
    assert all(q.is_dir() and not q.is_relative_to(ROOT.parents[2]) for q in inputs)
    start = manifest()
    path = ROOT / "checks.json"
    if path.exists():
        assert start == read(path)
    for method, receipt in METHODS.items():
        subprocess.run(
            [sys.executable, "-B", ROOT / (method + ".py"), *inputs],
            check=True,
            cwd=ROOT.parents[2],
            stdout=subprocess.DEVNULL,
            timeout=180,
            env=dict(
                os.environ,
                PROJ_NETWORK="OFF",
                OPENBLAS_NUM_THREADS="1",
                OMP_NUM_THREADS="1",
                PYTHONDONTWRITEBYTECODE="1",
            ),
        )
        assert sha(ROOT / (receipt + ".json")) == start["results"][receipt + ".json"]
        print("verified", receipt, flush=True)
    crosscheck()
    assert start == manifest()
    if not path.exists():
        with path.open("x") as f:
            json.dump(start, f, indent=2, sort_keys=True)
            f.write("\n")
    print(
        "Verified offline",
        len(QUESTIONS),
        "frozen questions and",
        len(METHODS),
        "recomputed receipts",
    )


if __name__ == "__main__":
    run()
