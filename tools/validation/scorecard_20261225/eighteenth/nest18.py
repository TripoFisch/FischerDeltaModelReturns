"""Apply measured-in-parent directional wave flux to the shore grid."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from gates import read
from shore import grid
from support import save

HERE = Path(__file__).resolve().parent


def run(event, scale, s, mode):
    section = read(f"section_{event}_{scale}")
    parent = next(
        (HERE.parent / "twelfth/evidence").glob(
            f"ocean_*-direction_{event}_{scale}.json"
        )
    )
    loc = json.loads(parent.read_bytes())["locations"][0]
    cfg, meta, xx, yy = grid(section, s)
    k = int(abs(yy - loc[1]).argmin() * len(xx) + abs(xx - loc[0]).argmin())
    cfg["probes"].append(k)
    meta["old_xy"] = [xx[k % len(xx)], yy[k // len(xx)]]
    assert (
        abs(
            max(z[0] for z in section["coarse"][240:])
            - json.loads(parent.read_bytes())["propagation"][5]["level"]
        )
        < 1e-9
    )
    assert mode in ("zero", "surf", "wet", "rough", "both", "split", "combined")
    if mode in ("split", "combined"):
        cfg.update(splitSeas=True)
    inc = read(f"incident_{event}_{scale}")
    cfg.update(
        waves=inc["waves"], weights=inc["weights"][str(s)], flux=inc["flux"], mode=mode
    )
    if mode in ("rough", "both"):
        cfg.update(resistance=True)
    p = subprocess.run(
        ["node", str(HERE / "nearshore18.mjs")],
        input=json.dumps(cfg, allow_nan=False),
        capture_output=True,
        text=True,
        check=False,
    )
    if p.returncode:
        raise RuntimeError(p.stderr[-600:])
    result = json.loads(p.stdout)
    assert (
        result["lost"] == 0
        and result["peakCourant"] < 1
        and result["closure"] < 1e-9
        and result["limited"] == 0
    ), result["peakCourant"]
    z = np.array(result.pop("result"))[240:]
    result.pop("storageSeries")
    save(
        f"{mode}_{event}_{scale}_{s}",
        {
            "meta": meta,
            "checks": result,
            "gate": z[:, 0].tolist(),
            "old": z[:, 1].tolist(),
        },
    )


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
