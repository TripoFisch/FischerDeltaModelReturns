"""One offline pass over the locked controls. Generated files must match on replay."""

import argparse
import json
import platform

import numpy as np

from grant_direction import direction
from grant_inputs import (
    HERE,
    PLANS,
    TERM,
    WINDOWS,
    digest,
    grid,
    input_files,
    readings,
    table,
)
from grant_mechanism import reconstruct
from grant_pumps import experiments

OUTPUT = ("patterns", "responses", "exports", "checks")


def save(name, doc):
    path = HERE / (name + ".json")
    data = (
        json.dumps(doc, allow_nan=False, default=lambda a: a.tolist(), indent=1) + "\n"
    )
    if path.exists():
        assert path.read_bytes() == data.encode(), path.name
    else:
        path.write_bytes(data.encode())


def receipt():
    result = {
        "plans": PLANS,
        "files": {"term91.csv": TERM},
        "python": platform.python_version(),
        "numpy": np.__version__,
        "inputs": {},
    }
    assert len(table()) == 92
    for path in sorted(HERE.glob("grant_*.py")):
        result["files"][path.name] = digest(path)
    for name, h in PLANS.items():
        if (HERE / name).exists():
            assert digest(HERE / name) == h
    for year in WINDOWS:
        for _, _, path, item in input_files(year):
            result["inputs"][path.name] = item["sha256"]
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["lock", "evaluate", "verify"])
    action = p.parse_args().action
    if action == "lock":
        assert not any((HERE / (n + ".json")).exists() for n in OUTPUT)
        save("protocol", receipt())
        return
    assert receipt() == json.loads((HERE / "protocol.json").read_text())
    d, r, checks = {}, {}, {}
    for year, months in WINDOWS.items():
        raw = readings(year)
        if year == 2024:
            save("exports", experiments(raw))
        for month in months:
            if month in (6, 8):
                continue
            block = grid(raw, year, month)
            tag = f"{year}-{month:02d}"
            checks[tag] = {
                k: {
                    "available": np.isfinite(a[:, 0]).sum(),
                    "total": len(a),
                    "flagged": a[:, 1].sum(),
                    "approved": a[:, 2].sum(),
                }
                for k, a in block.items()
            }
            cases = (
                "all",
                "clean",
                "approved",
                "first30",
                "earlier",
                "later",
                "higher",
                "lower",
            )
            d[tag] = {mode: direction(block, mode) for mode in cases}
            if tag == "2026-11":
                # Seven full days after confirmed removal. Keep the sample-size gate.
                d[tag]["after_removal"] = direction(
                    {k: a[23 * 96 :] for k, a in block.items()}, "all"
                )
            r[tag] = {
                f"{site}-{offset:+d}": reconstruct(
                    block[site][:, 0], block["grant"][:, 0], offset
                )
                for site in ("old", "middle")
                for offset in (0, -1, 1)
            }
    for key, obj in (("checks", checks), ("patterns", d), ("responses", r)):
        save(key, obj)
    signed = {n: digest(HERE / (n + ".json")) for n in OUTPUT + ("protocol",)}
    if action == "verify":
        assert signed == json.loads((HERE / "evaluated.json").read_text())
    else:
        save("evaluated", signed)
    print(action, len(checks), "periods", signed)


if __name__ == "__main__":
    main()
