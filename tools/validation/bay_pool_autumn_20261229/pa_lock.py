"""Seal the fixed comparison before opening either earlier period."""

import sys

from of_fetch import now

from pa_source import (
    CACHE,
    HERE,
    OLDER,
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
    "biological-plan.md": "f98d2db397fdab4f35703afbf6097234f5e1b1199e3b52b6c5284d8f615cb9e5",
    "clock-plan.md": "31ac4ccb9276e65381270b499a1b9bb5cbb2063b6cc0b0f48c8c71faa2541cf1",
    "oxygen-plan.md": "d7632ff473a7ed93acca70fa0245275f3e72ff2ffaddcf5d383cc4ad90d1e794",
    "ranges-plan.md": "7c00603564eac87bf022a23650703689583ad881c7bb2ea791857d71939f4a1b",
    "source-plan.md": "bbde4c9f74c2ccf0636ae539fca5f982283aa43b238d4a471066aceb60d35ce7",
    "temperature-plan.md": "4e82e55ebf7806aad6de9824fc3a797a4b50809ed8eef7eaf16115d894a6ebba",
    "trajectory-plan.md": "fc0433dc99f4113303e81686329d5ee24f3e11e4965710765f8748c727c54eb0",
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
    for name in (
        "pt_eval.py",
        "pt_history.py",
        "pt_source.py",
        "pt_lock.py",
        "queries.json",
        "support-2021.json",
        "support-2023.json",
    ):
        deps["tools/validation/bay_pool_transfer_20261229/" + name] = digest(
            OLDER / name
        )
    return deps


def create():
    assert not any(CACHE.iterdir()) and not (HERE / "pre.json").exists()
    save("queries", registry())
    names = public_files()
    assert all(
        k in names
        for k in (
            "pa_eval.py",
            "pa_source.py",
            "pa_lock.py",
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
    for year in (2021, 2023):
        for ext in ("bin", "receipt"):
            p = CACHE / f"csv-{year}-08-02.{ext}"
            proof[p.name] = digest(p)
    outputs["formats.json"] = digest(HERE / "formats.json")
    save("evaluated", {"utc": now(), "inputs": proof, "files": outputs})


def complete():
    verify()
    inputs()
    for k, h in read("evaluated")["files"].items():
        assert digest(HERE / k) == h, k


if __name__ == "__main__":
    {fn.__name__: fn for fn in (create, verify, finish, complete)}[sys.argv[1]]()
