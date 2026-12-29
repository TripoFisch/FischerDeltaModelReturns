"""Pin prior evidence without republishing raw hydrometric records."""

from pathlib import Path

from gl_extra import RAW, check, urls
from gl_source import (
    BIO,
    CACHE,
    GRID,
    HERE,
    HP,
    OF,
    ROOT,
    TS,
    VAL,
    YEARS,
    digest,
    read,
    save,
)

PLANS = {
    "checks-plan.md": "e7475191ffb37564f53115a71444e413096c990e0c122d754e07d10f9300feb0",
    "confidence-plan.md": "d2e4b389ff20298cd5244da6c3fc27693fb67236859a8de64a66bbceda8ee4d9",
    "correction-plan.md": "685e1b6069a1340845ec6259938a11fef11e95de68d68926c171ce59c0045a77",
    "forecast-plan.md": "42b14df6f15b283c0567db2ab12da85d767fe95eb7dc376f48cba00e325cb2c9",
    "fresh-plan.md": "cd8e78703f614c7e4cb9adfc342a7724b6a7ead9e28b86402a906b4432db178c",
    "frozen-plan.md": "648ffa5ac5efab3609e4890fead99344ccf988e996c3a4be8cc8649c66a0d976",
    "jump-plan.md": "e20d3497bc8a5664ee6829cfec7a94b835d643e92a7a4d8da3b101da4c1aa98d",
    "lineage-plan.md": "bd865beb3688a7a2309103472d184f9785a614c656da778c6d6eefe1a5774150",
    "operations-plan.md": "340f203c5864b222d0f5251a72b46227f7cfbcf99700fcc98d4a03260bc28181",
    "routing-plan.md": "c075a411391891f5f1dd71a0529b9fcd4bd16a5740592418e6ab95e3f883d0da",
    "sources-plan.md": "94edebab5ab42d97ce8c7bf4231e6dd3b5bfac096f81a786c8e420966963c770",
    "stage-plan.md": "8a301d3287b938fdacaef49174db6e06f304b4252f03e910ed3db0e6833df83e",
}


def dependencies():
    paths = [
        GRID / ("gridley_" + s + ".py")
        for s in (
            "sources",
            "data",
            "history",
            "issued",
            "metrics",
            "release",
            "packet",
            "wave",
        )
    ]
    paths.extend(
        [
            VAL / "river_budget/inputs/tributary_measurements.json",
            ROOT / "regions/sf-bay-delta/feather.json",
            ROOT / "python/fdmr_adapters/cnrfc.py",
            BIO / "receipts.json",
            HP / "seasonal.json",
            OF / "of_fetch.py",
        ]
    )
    for y in YEARS:
        for root, key in (
            (GRID, "water"),
            (GRID, "issued"),
            (TS, "source"),
            (OF, "support"),
            (OF, "balance"),
        ):
            paths.append(root / f"{key}-{y}.json")
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(paths)}


def inputs():
    known = {}
    roots = CACHE | {"SCR": RAW}
    for y in YEARS:
        for k, doc in read(f"support-{y}")["receipts"].items():
            known[k] = doc["file_sha256"]
        for key, row in read(f"issued-{y}", GRID).items():
            if key[4:8] != "0803":
                known["GRCACHE/" + row["path"]] = row["sha256"]
        name = f"paths-{y}.npz"
        known["BIOCACHE/" + name] = digest(CACHE["BIOCACHE"] / name)
    for folder, names in (
        ("SCR", urls()),
        ("BIOCACHE", ("station-THA", "station-GRL")),
    ):
        for name in names:
            for suffix in (".bin", ".receipt"):
                key = name + suffix
                known[folder + "/" + key] = digest(roots[folder] / key)
    for path, expected in known.items():
        k, f = path.split("/")
        assert Path(f).name == f and expected == digest(roots[k] / f)
    return known


def complete():
    check()
    assert set(read("pre")["host_plans"].items()) <= set(PLANS.items())
    heat = read("heat")
    assert (
        sum(
            heat[str(y)]["available"]["historical_launch_estimates"]["prior"][
                "positive"
            ]
            for y in (2024, 2026)
        )
        == 43
    )
    for y in YEARS:
        for s in ("civil", "fixed"):
            for age in ("1", "2"):
                q = read(f"correction-{y}")[s][age]["six"]["score"]
                d, g = q["smooth"], q["previous"]
                assert (
                    d["n"] == g["n"] and d["rmse"] < g["rmse"] and d["mae"] < g["mae"]
                )
                assert (
                    d["change"]["caught"] >= g["change"]["caught"]
                    and d["change"]["false"] <= g["change"]["false"]
                )
    names = {
        p.name: digest(p)
        for p in sorted(HERE.iterdir())
        if p.is_file()
        and p.suffix in (".py", ".json")
        and p.name not in ("receipts.json", "verify_final.py", "evaluated.json")
    }
    save(
        "evaluated",
        {
            "host_plans": PLANS,
            "files": names,
            "dependencies": dependencies(),
            "inputs": inputs(),
        },
    )


if __name__ == "__main__":
    complete()
