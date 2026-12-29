"""Seal the fixed comparison before opening either earlier period."""

import sys

from of_fetch import now

from pt_source import (
    CACHE,
    HERE,
    ROOT,
    WAVES,
    YEARS,
    digest,
    read,
    registry,
    save,
    source,
)
from verify_final import deps, inputs, public_files

PLANS = {
    "analog-plan.md": "92e16bc3ed5a54c9c66236703e17483e55d11291a7c4ca41066ec9b6e55edb00",
    "bounds-plan.md": "1c91000377138313599eaa139d0a6212eb806a183326ebf74f6c3a3fa57e19d9",
    "events-plan.md": "7658bbb95033416b648b09bf05e4fa310c043b71a05da2d26b0d83bb86900539",
    "oxygen-plan.md": "2208389418d4669ec000a51987a38846bb9db241f4b6b9a5fa2ed414d9113124",
    "support-plan.md": "0dfe2c395f8c2cc7105172128bd226ac22f4b51f4240f4457ccc4eec675e02db",
    "temperature-plan.md": "145cd4b3675f082c016dd11639c284a6d2a3d5c5bc97c93c38a4c5a2575609f2",
}


def dependencies():
    reference = read("receipts", WAVES)
    deps = dict(reference["dependencies"])
    for name in (
        "pw_eval.py",
        "pw_models.py",
        "pw_score.py",
        "pw_route.py",
        "pw_guard.py",
        "pw_shift.py",
        "pw_source.py",
        "pw_lock.py",
        "arrival.json",
        "bands.json",
    ):
        assert digest(WAVES / name) == reference["files"][name]
        deps["tools/validation/bay_pool_waves_20261229/" + name] = digest(WAVES / name)
    for name, h in deps.items():
        if not name.startswith("tools/validation/bay_pool_waves_20261229/"):
            assert digest(ROOT / name) == h
    return deps


def create():
    assert not any(CACHE.iterdir()) and not (HERE / "pre.json").exists()
    save("queries", registry())
    names = public_files()
    assert all(
        k in names
        for k in (
            "pt_eval.py",
            "pt_history.py",
            "pt_source.py",
            "pt_lock.py",
            "verify_final.py",
            "design.md",
            "test.json",
        )
    )
    save(
        "pre",
        {
            "utc": now(),
            "files": names,
            "host_plans": PLANS,
            "dependencies": dependencies(),
        },
    )


def verify():
    z = read("pre")
    assert z["dependencies"] == deps()
    assert z["host_plans"] == PLANS and registry() == read("queries")
    for name, h in z["files"].items():
        assert digest(HERE / name) == h


def finish():
    verify()
    assert not (HERE / "evaluated.json").exists()
    proof = {}
    outputs = {"pre.json": digest(HERE / "pre.json")}
    for year in YEARS:
        for name in source(year):
            for ext in ("bin", "receipt"):
                p = CACHE / (name + "." + ext)
                proof[p.name] = digest(p)
        for prefix in ("support", "replay", "range", "alerts"):
            p = HERE / f"{prefix}-{year}.json"
            outputs[p.name] = digest(p)
    save("evaluated", {"utc": now(), "inputs": proof, "files": outputs})


def complete():
    verify()
    inputs()
    for k, h in read("evaluated")["files"].items():
        assert digest(HERE / k) == h, k


if __name__ == "__main__":
    {fn.__name__: fn for fn in (create, verify, finish, complete)}[sys.argv[1]]()
