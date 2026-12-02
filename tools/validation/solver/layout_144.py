"""A tidefile's layout from the driver against HYDRO's own (#144), and DWR's
QUAL on each.

From a run folder whose flows HYDRO made (RUN_DIR: config.inp, hydro.inp,
qual_ec.inp and HYDRO's tidefile), in WORK:

1. The layout: `layout.Layout.from_inputs` on the run's hydro.inp, against
   HYDRO's tidefile, attribute by attribute, table by table and field by
   field, byte for byte. Expected: everything the same but the creation
   date, and the virtual cross-sections, off in the last bit in some rows
   (only GTM reads them; QUAL does not).
2. QUAL twice over the run's first DAYS (QUAL starts a day after HYDRO):
   on HYDRO's own records in HYDRO's layout (copied from its tidefile), and
   on the same records in our layout. Both tidefiles are written by
   `tidefile.write`, so they differ in their layout only. Expected: QUAL's
   output the same to the bit, at every EC station and in its HDF5 output,
   its echo of its inputs (input/*) once each folder's own paths are put
   aside (`compare_outputs`).

usage (on the runner, holding the experiment lock):
  flock -w 3000 /srv/fdmr-data/.experiment.lock nice -n 15 \\
    python layout_144.py RUN_DIR --work WORK [--days 3] [--json OUT] [--keep]
"""

from __future__ import annotations

import argparse
import json
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from fdmr_plugins.dsm2 import driver, layout, ours, output, study, tidefile
from fdmr_plugins.dsm2.fields import interval_s, tidefile_start
from fdmr_runner.delta import DSM2_ROOT

DSM2_BIN = DSM2_ROOT / "bin"
REGION = Path(__file__).resolve().parents[3] / "regions" / "sf-bay-delta"
SKIP_ATTRS = {"Creation date", "Data source"}


def _raw(a: np.ndarray, field: str | None = None) -> bytes:
    return (a[field] if field else a).tobytes()


def compare_layouts(a_path: Path, b_path: Path) -> dict:
    """Every difference between two tidefiles' layouts: attributes, input
    tables and geometry, compared as stored (field by field, byte for byte)."""
    import h5py

    out: dict = {"attributes": [], "tables": {}, "same": [], "virtual_xsect": {}}
    with h5py.File(a_path, "r") as fa, h5py.File(b_path, "r") as fb:
        ha, hb = fa["hydro"], fb["hydro"]
        for k in sorted((set(ha.attrs) | set(hb.attrs)) - SKIP_ATTRS):
            va, vb = ha.attrs.get(k), hb.attrs.get(k)
            if va is None or vb is None or not np.array_equal(np.asarray(va), np.asarray(vb)):
                out["attributes"].append({"name": k, "hydro": repr(va), "ours": repr(vb)})
        for grp in ("input", "geometry"):
            ga, gb = ha[grp], hb[grp]
            for k in sorted(set(ga) | set(gb)):
                name = f"{grp}/{k}"
                if k not in ga or k not in gb:
                    out["tables"][name] = "only in " + ("HYDRO's" if k in ga else "ours")
                    continue
                a, b = ga[k][:], gb[k][:]
                if a.dtype != b.dtype or a.shape != b.shape:
                    out["tables"][name] = f"{a.dtype}{a.shape} against {b.dtype}{b.shape}"
                    continue
                fields = a.dtype.names or (None,)
                bad = [f for f in fields if _raw(a, f) != _raw(b, f)]
                if not bad:
                    out["same"].append(name)
                    continue
                desc = {}
                for f in bad:
                    x, y = (a[f], b[f]) if f else (a, b)
                    if x.dtype.kind == "f":
                        d = np.abs(x.astype(float) - y.astype(float))
                        desc[f or "values"] = {"rows": int((d > 0).sum()), "largest": float(d.max())}
                    else:
                        desc[f or "values"] = {"rows": int(sum(p.tobytes() != q.tobytes() for p, q in zip(x, y)))}
                out["tables"][name] = desc
    return out


def _without_paths(rows: list, paths: list[tuple[str, str]]) -> list:
    """An input echo's rows, each string field with the folder's own paths
    (`paths`, (path, placeholder), longest first) replaced and its padding
    stripped; numbers as their exact bits."""
    subs = [(v.encode(), t.encode()) for p, t in paths for v in dict.fromkeys((p, p.lower()))]

    def one(v):
        if isinstance(v, bytes):
            for p, t in subs:
                v = v.replace(p, t)
            return v.rstrip(b"\0 ")
        if isinstance(v, float):
            return v.hex()
        return v

    return [tuple(one(v) for v in (r if isinstance(r, tuple) else (r,))) for r in rows]


def compare_outputs(a: Path, b: Path, paths_a: list[tuple[str, str]], paths_b: list[tuple[str, str]]) -> dict:
    """QUAL's HDF5 output in two folders, every dataset compared as stored.
    QUAL's echo of its inputs (input/*) holds each folder's own paths (its
    STUDYDIR and TEMPDIR, its temp_dir, its tidefile, its output files): an
    echo that differs as stored is compared again with each folder's paths
    (`paths_a`, `paths_b`) put back to the same placeholders, and counts as
    the same if then it is, field by field, to the bit."""
    import h5py

    res = {}
    for fa in sorted((a / "output").glob("*.h5")):
        fb = b / "output" / fa.name
        if not fb.exists():
            continue
        same, differ, by_path = 0, [], {}
        with h5py.File(fa, "r") as x, h5py.File(fb, "r") as y:
            def visit(name, obj):
                nonlocal same
                if not isinstance(obj, h5py.Dataset) or name not in y:
                    return
                p, q = obj[()], y[name][()]
                if p.tobytes() == q.tobytes():
                    same += 1
                    return
                if name.startswith("input/") and p.dtype == q.dtype and p.shape == q.shape:
                    rp, rq = _without_paths(p.tolist(), paths_a), _without_paths(q.tolist(), paths_b)
                    if rp == rq:
                        fields = p.dtype.names or (None,)
                        by_path[name] = [f for f in fields if (p[f] if f else p).tobytes() != (q[f] if f else q).tobytes()]
                        return
                differ.append(name)
            x.visititems(visit)
        res[fa.name] = {"same": same, "differ": differ, "same_but_paths": by_path}
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--days", type=float, default=3.0, help="HYDRO's records to keep; QUAL starts a day in")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--keep", action="store_true", help="keep the written tidefiles")
    a = ap.parse_args()
    if ours.made_by(a.run_dir) != "hydro":
        raise SystemExit("the run's flows are our solver's: this check needs a run whose tidefile HYDRO wrote")
    tf = output.tidefile(a.run_dir).resolve()
    import h5py

    with h5py.File(tf) as h:
        d = h["hydro/data/channel flow"]
        t0, dt = tidefile_start(d.attrs["start_time"][0]), interval_s(d.attrs["interval"][0])
    steps = int(a.days * 86_400 // dt)
    a.work.mkdir(parents=True, exist_ok=True)
    res: dict = {"run": str(a.run_dir), "days": a.days}

    # 1. The layout.
    t = time.time()
    inputs = driver.read(a.run_dir / "hydro.inp")
    lay = layout.Layout.from_inputs(inputs, t0)
    res["layout_s"] = round(time.time() - t, 1)
    rec = tidefile.from_tidefile(tf, 0, steps + 1)
    theirs, mine = a.work / "hydro_layout.h5", a.work / "our_layout.h5"
    tidefile.write(tf, theirs, 0, rec, f"HYDRO's own records in HYDRO's layout ({tf.name})")
    tidefile.write(lay, mine, 0, rec, f"HYDRO's own records ({tf.name}) in the driver's layout (#144)")
    del rec
    cmp = compare_layouts(theirs, mine)
    res["layout"] = cmp
    print(f"layout from the driver in {res['layout_s']} s: {len(cmp['same'])} tables the same, "
          f"{len(cmp['tables'])} not, {len(cmp['attributes'])} attributes not", flush=True)
    for k, v in cmp["tables"].items():
        print(f"  {k}: {v}")
    for v in cmp["attributes"]:
        print(f"  attribute {v['name']}: HYDRO {v['hydro']}, ours {v['ours']}")

    # 2. QUAL on each.
    end = t0 + steps * dt
    folders = {"hydro_layout": theirs, "our_layout": mine}
    for name, f in folders.items():
        study.qual_copy(a.run_dir, a.work / name, "qual_ec.inp", [("runtime", "length", str(f))], a.work / name / "t", end)

    def one(name: str) -> tuple[str, float]:
        return name, study.run(str(DSM2_BIN / "qual"), "qual_ec.inp", a.work / name)

    with ThreadPoolExecutor(2) as ex:
        secs = dict(ex.map(one, folders))
    res["qual_s"] = {k: round(v) for k, v in secs.items()}
    tool = str(DSM2_BIN / "dsstool")
    output_a = tomllib.loads((REGION / "dsm2.toml").read_text(encoding="utf-8"))["output_a"]
    from qual_on_ours import ec_stations  # this folder's own tool

    first = t0 + 86_400 + 900  # QUAL's first quarter hour
    n = (end - first) // 900
    stations, worst = [], 0.0
    for st in ec_stations(a.work / "hydro_layout"):
        x = output.station_series(a.work / "hydro_layout", tool, output_a, "ec", st, first, n)
        y = output.station_series(a.work / "our_layout", tool, output_a, "ec", st, first, n)
        x = np.array([np.nan if v is None else v for v in x])
        y = np.array([np.nan if v is None else v for v in y])
        same = bool(np.array_equal(x, y, equal_nan=True))
        diff = float(np.nanmax(np.abs(x - y))) if np.isfinite(x - y).any() else 0.0
        worst = max(worst, diff)
        stations.append({"station": st, "values": int(np.isfinite(x).sum()), "same": same, "max_abs": diff})
    res["ec_stations"] = stations
    paths = {k: [(str(f), "<tidefile>"), (str(a.work / k), "<folder>")] for k, f in folders.items()}
    res["qual_hdf5"] = compare_outputs(a.work / "hydro_layout", a.work / "our_layout",
                                       paths["hydro_layout"], paths["our_layout"])
    n_same = sum(s["same"] for s in stations)
    print(f"QUAL: {n_same} of {len(stations)} EC stations the same to the bit; largest difference {worst:.3g} uS/cm")
    for k, v in res["qual_hdf5"].items():
        print(f"QUAL's {k}: {v['same']} datasets the same, {len(v['same_but_paths'])} the same but for the "
              f"folders' own paths, {len(v['differ'])} not {v['differ'][:5]}")
        for name, fields in v["same_but_paths"].items():
            print(f"  {name}: paths in {', '.join(f or 'values' for f in fields)}")
    res["passed"] = (n_same == len(stations) and all(not v["differ"] for v in res["qual_hdf5"].values()))
    print("PASSED: QUAL is the same on our layout" if res["passed"] else "FAILED: QUAL differs on our layout")
    if a.json:
        a.json.write_text(json.dumps(res, indent=1), encoding="utf-8")
    if not a.keep:
        for f in folders.values():
            f.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
