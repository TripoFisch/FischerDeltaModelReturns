"""Exercise short synthetic cases only. Matching schedules and immutable output."""

import hashlib
import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from test_sea import REGION, T0, h5py
from test_sea_component_retry import H, failures, sea, window


def run_case(folder, variable=None, cached=False, varied=False):
    with pytest.MonkeyPatch.context() as mp:
        work, out, old, tb, run = window.__wrapped__(folder, mp)
        initial = (old / "reach.json").read_bytes()
        tb.end += sea.DAY
        cfg = sea.load(REGION)
        if cached:
            sea.fetch(
                cfg,
                work,
                "cm",
                [(kind, T0, tb.end) for kind in sea.KINDS],
                None,
                tb,
                T0 + 9 * H,
            )
            for entry in sea.ledger(work):
                if (
                    entry["fetched"] == T0 + 9 * H
                    and variable in cfg["datasets"][entry["kind"]]["variables"]
                ):
                    with h5py.File(work / "files" / entry["file"], "r+") as file:
                        file.move(variable, "other")
        orig = sea.cmems.subset

        def missing(cmd, ds, names, box, path, *a, **kw):
            orig(cmd, ds, names, box, path, *a, **kw)
            if variable in names:
                with h5py.File(path, "r+") as f:
                    f.move(variable, "unused")

        def lost(*a, **kw):
            raise OSError("synthetic link unavailable")

        before = {
            e["file"]: hashlib.sha256(
                (work / "files" / e["file"]).read_bytes()
            ).hexdigest()
            for e in sea.ledger(work)
        }
        history = []
        hours = sea.wanted(cfg, T0, tb.end)
        for hour in [10] if variable else [10, 11, 12, 13, 14, 15, 16]:
            with mp.context() as m:
                if variable and not cached:
                    m.setattr(sea.cmems, "subset", missing)
                if not variable:
                    if hour == 13:
                        m.setattr(sea.cmems, "subset", lost)
                    else:
                        failures(m, {"vo": "surface" if varied and hour % 2 else "all"})
                try:
                    value = run(hour)
                    state = "none" if value is None else "published"
                except (ValueError, KeyError) as err:
                    state = type(err).__name__
                ledger = sea.ledger(work)
                assert (out / "latest").resolve() == old.resolve()
                assert (old / "reach.json").read_bytes() == initial
                assert all(
                    hashlib.sha256((work / "files" / n).read_bytes()).hexdigest() == v
                    for n, v in before.items()
                )
                history.append(
                    {
                        "status": state,
                        "ledger": len(ledger),
                        "rejected": sum("missing_on_mesh" in e for e in ledger),
                        "files": len(list((work / "files").glob("*.nc"))),
                        "bytes": sum(
                            p.stat().st_size for p in (work / "files").glob("*.nc")
                        ),
                        "retry": [
                            k
                            for k, _, _ in sea.to_fetch(
                                cfg, ledger, hours, T0 + (hour + 1) * H
                            )
                        ],
                    }
                )
        try:
            start = len(tb.calls)
            fresh = run(hour + 1)
            assert fresh is not None
            meta = json.loads((fresh / "reach.json").read_bytes())
            result = {
                "time": (meta["sea_checked"] - T0) // H,
                "end": (meta["sea_end"] - T0) // H,
                "downloads": sum(c[1] == "subset" for c in tb.calls[start:]),
            }
        except (ValueError, KeyError) as err:
            result = type(err).__name__
        return {"history": history, "recovery": result}


def test():
    out = {}
    with redirect_stdout(StringIO()):
        for n in [None, "uo", "vo", "so", "thetao", "zos"]:
            for mode in [False, True]:
                with TemporaryDirectory() as d:
                    out[str(n) + "_" + str(mode)] = run_case(
                        Path(d), n, mode if n else False, mode
                    )
    return out


if __name__ == "__main__":
    print(json.dumps(test(), indent=1))
