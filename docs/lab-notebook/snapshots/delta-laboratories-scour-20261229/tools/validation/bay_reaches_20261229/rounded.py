"""Numerical reach of the Li et al. flume with the archived Sturgeon solver."""

from pathlib import Path
from io import BytesIO
import hashlib, zipfile, os, json, subprocess, sys
import numpy as np
from scipy.ndimage import distance_transform_edt, label
from scipy.interpolate import RegularGridInterpolator
from junction_archive import D, here


def file(name):
    p = D / "rounded.zip"
    r = json.loads((here / "junction-source.json").read_bytes())["rounded"]
    assert hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]
    with zipfile.ZipFile(p) as z:
        [s] = [t for t in z.namelist() if t.endswith("/" + name)]
        return z.read(s)


def bed(scale, upstream, flat):
    a = np.loadtxt(BytesIO(file("topo.dat")), skiprows=8)
    x, y = [np.unique(v) for v in a.T[:2]]
    b = np.full((len(y), len(x)), np.nan)
    b[np.searchsorted(y, a[:, 1]), np.searchsorted(x, a[:, 0])] = a[:, 2]
    ii = np.isfinite(b)
    assert ii.sum() == len(a) and label(ii)[1] == 1
    dx = 0.05 / scale
    x0 = x[0] - 0.025
    y0 = y[0] - 0.025
    ex = 60 * upstream
    sw = 40 * upstream
    xf = x0 + (np.arange(-ex * scale, len(x) * scale) + 0.5) * dx
    yf = y0 + (np.arange(-sw * scale, len(y) * scale) + 0.5) * dx
    X, Y = np.meshgrid(xf, yf)
    fill = b[
        tuple(distance_transform_edt(~ii, return_distances=False, return_indices=True))
    ]
    bb = RegularGridInterpolator((y, x), fill, bounds_error=False, fill_value=None)(
        (np.clip(Y, y[0], y[-1]), np.clip(X, x[0], x[-1]))
    )
    wet = np.zeros_like(bb, bool)
    wet[sw * scale :, ex * scale :] = np.repeat(np.repeat(ii, scale, 0), scale, 1)
    west = wet.copy()
    south = wet.copy()
    if upstream:
        # Keep the mouth of the survey fixed. Translate the two walls
        # upstream from the measured end at a 60-degree tributary angle.
        south = (Y < y0) & (
            abs(X + 0.45 - (Y - y0) / np.sqrt(3.0)) < 0.5 / np.sin(np.pi / 3)
        )
        west = (X < x0) & (Y > -0.005) & (Y < 0.995)
        bb[south | west] = 0.0
        wet |= south | west
    z = np.where(wet, 0.0 if flat else bb, np.nan)
    assert label(wet)[1] == 1
    ids = np.arange(wet.size).reshape(wet.shape)
    ports = [ids[:, 0][wet[:, 0]], ids[0][wet[0]], ids[:, -1][wet[:, -1]]]
    assert all(len(t) > 5 for t in ports)
    return dx, xf, yf, z, ports


def run(key, scale, scheme, upstream=0, flat=False, rough=0.015, rate=1.0, seconds=100):
    dx, x, y, z, ports = bed(scale, upstream, flat)
    hz = (100 if scheme == "direct" else 40) * scale
    path = D / (key + ".txt")
    with path.open("w") as f:
        print(len(x), len(y), dx, hz, seconds, 0.13, rough, rate, file=f)
        np.savetxt(f, z, fmt="%.14g")
        for p in ports:
            print(len(p), *p, file=f)
    result = subprocess.run([D / "rounded", path, scheme], capture_output=True)
    rec = dict(
        tag=key,
        hz=hz,
        dx=dx,
        scheme=scheme,
        extended=upstream,
        flat=bool(flat),
        duration=seconds,
        rough=rough,
        rate=rate,
        widths=[round(dx * len(r), 7) for r in ports],
        geometry=hashlib.sha256(path.read_bytes()).hexdigest(),
        status=result.returncode,
    )
    if result.returncode:
        rec["failure"] = result.stderr.decode(errors="replace")[-400:]
    else:
        h, p = result.stdout.split(b"\n", 1)
        keys = "steps traffic residual speed floor start end in_main in_branch outlet main branch out".split()
        rec.update(dict(zip(keys, map(float, h.split()), strict=True)))
        m = np.loadtxt(BytesIO(p))
        pp = m[:, 0].astype(int)
        assert np.array_equal(pp, np.flatnonzero(np.isfinite(z)))
        previous = m[:, 1:4]
        now = m[:, 4:]
        drift = now - previous
        rec.update(
            du=float(np.sqrt(np.mean(drift[:, :2] ** 2))),
            dz=float(abs(drift[:, 2]).max()),
            out_error=float(abs(rec["out"] + 0.06 * rate)),
            balance=float(abs(rec["residual"]) / max(1.0, rec["traffic"])),
        )
        rec["stable"] = (
            rec["du"] < 0.005 and rec["out_error"] < 0.0006 and rec["balance"] < 1.0e-7
        )
        if not rate:
            assert (
                abs(now[:, :2]).max() < 1.0e-10
                and np.max(abs(now[:, 2] - 0.13)) < 1.0e-10
            )
        np.savez_compressed(D / (key + ".npz"), x=x, y=y, z=z, fields=m)
        rec["values"] = hashlib.sha256(m.tobytes()).hexdigest()
    return rec


def test(family, scale):
    options = dict(
        control=[
            ("dry", "semi", 0, False, 0.015, 0.0),
            ("survey", "semi", 0, False, 0.015, 1.0),
            ("repeat", "direct", 0, False, 0.015, 1.0),
        ],
        shape=[
            ("smooth", "semi", 0, True, 0.015, 1.0),
            ("far", "semi", 1, False, 0.015, 1.0),
            ("farfast", "direct", 1, False, 0.015, 1.0),
            ("plain", "direct", 0, True, 0.015, 1.0),
        ],
        rough=[
            ("easier", "semi", 0, False, 0.01, 1.0),
            ("harder", "semi", 0, False, 0.02, 1.0),
            ("smootheasy", "semi", 0, True, 0.01, 1.0),
            ("farhard", "semi", 1, False, 0.02, 1.0),
        ],
    )
    for word, scheme, up, f, r, v in options[family]:
        key = f"lig-{scale}-{word}"
        data = run(key, scale, scheme, up, f, r, v, seconds=25 if not v else 100)
        (here / (key + ".json")).write_text(json.dumps(data, indent=2) + "\n")
        print(
            key,
            data["status"],
            data.get("balance"),
            data.get("du"),
            data.get("out_error"),
            data.get("failure", ""),
            flush=True,
        )


if __name__ == "__main__":
    test(sys.argv[1], int(sys.argv[2]))
