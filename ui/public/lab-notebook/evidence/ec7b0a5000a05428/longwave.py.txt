"""Check whether the requested archive offers a matching longwave driver."""

import json
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from urllib.parse import urlencode
import time

from collect import GFS, MODEL, HERE, case, digest, parents, original
from driver import read, emit


def query(folder, run, variable, online):
    url = (
        MODEL
        + "?"
        + urlencode(
            dict(
                run=f"{run:%Y-%m-%dT%H:%M}",
                **GFS,
                timezone="UTC",
                hourly=variable,
                models="gfs_global",
                cell_selection="nearest",
                elevation="nan",
                forecast_hours=19,
            )
        )
    )
    path = folder / (variable + ".json")
    if not path.exists():
        if not online:
            raise FileNotFoundError(path)
        try:
            with urlopen(
                Request(
                    url,
                    headers={
                        "User-Agent": "Sturgeon Delta research https://tripofisch.com/sturgeon/"
                    },
                ),
                timeout=24,
            ) as stream:
                status = stream.status
                raw = stream.read(5000)
        except HTTPError as exc:
            if exc.code != 400:
                raise
            status = exc.code
            raw = exc.read(5000)
        assert len(raw) < 5000
        emit(path, json.dumps(dict(status=status, reply=json.loads(raw))).encode())
        time.sleep(0.3)
    result = json.loads(path.read_bytes())
    return dict(
        url=url,
        sha256=digest(path),
        status=result["status"],
        units=result["reply"].get("hourly_units", {}).get(variable),
        error=result["reply"].get("reason", ""),
    )


def test(folder, live):
    _, issue, run = case("09-18")
    files, objects = parents(folder, "09-18")
    checks = []
    for h in (18, 336):
        path, record = original(folder, run, objects, h, "DLWRF")
        sample, unit = read(path, run, h, "DLWRF")
        checks.append(dict(record, start_h=h - 6, end_h=h, mean_wm2=sample, unit=unit))
    return dict(
        issue=issue.isoformat(),
        cycle=run.isoformat(),
        native=checks,
        publication=files["surface"],
        point_queries=[
            query(folder, run, name, live)
            for name in ("longwave_radiation", "downward_longwave_radiation")
        ],
        full_driver=False,
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    folder = Path(sys.argv[1]).resolve()
    assert not folder.is_relative_to(HERE.parents[2])
    result = test(folder, sys.argv[2:] == ["fetch"])
    print(result["point_queries"], [v["mean_wm2"] for v in result["native"]])
    emit(
        HERE / "longwave.json",
        (json.dumps(result, indent=2, allow_nan=False) + "\n").encode(),
    )
