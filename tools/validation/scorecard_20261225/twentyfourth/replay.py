"""Run frozen Delta branches on a private Linux runner with the archived inputs."""
import argparse
import hashlib
import json
import pickle
import shutil
import sqlite3
import zlib
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import numpy as np

from branches import ISSUES, free, junction_flux, mean_ec, qd, reconcile, water_hash
from fdmr_plugins.dsm2 import operate, shadow_transport
from fdmr_plugins.transport.salt_restart import initialize
from fdmr_runner import delta, shadow


def issued(ledger, issue):
    """Use the history actually archived for this issue. Never read later revisions."""
    history = {}
    query = """SELECT p.site, b.state, r.published FROM baseline_snapshots b
               JOIN points p ON b.point=p.id JOIN publication_receipts r USING(cycle,kind)
               WHERE b.cycle=? AND b.kind='live:ours' AND p.reach='delta' AND p.field='ec'"""
    with closing(sqlite3.connect(ledger.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        for site, raw, pub in conn.execute(query, (issue,)):
            s = json.loads(raw)
            data = zlib.decompress(bytes.fromhex(s["history_zlib_hex"]))
            assert hashlib.sha256(data).hexdigest() == s["history_sha256"]
            assert s["origin"] <= issue and s["captured_at"] <= pub
            history[site] = [(t, v) for t, v, _, write in json.loads(data)["rows"]
                             if issue - 25*3600 < t <= issue and write <= s["captured_at"]]
    return history


def prepare(region, case, work):
    """Use the normal runner to generate hydraulics, stopping before transport."""
    cfg = delta.load(region)
    shutil.copytree(case, work / "run", ignore=shutil.ignore_patterns(
        "*.log", "*.bin", "*.hof", "*.qof", "*.hrf", "gtm_sed.h5", "qual_temp.h5"))
    series = operate.series_on_steps

    def relocate(row, *args, **kwargs):
        n, fill, fn, path = row
        copy = work / "run" / Path(fn).name
        if Path(fn).parent.name == case.name and copy.exists():
            fn = str(copy)
        return series((n, fill, fn, path), *args, **kwargs)

    class Ready(Exception):
        pass

    def cache(*args, salt_start=None, **kwargs):
        # solve() takes a forecast restart. prepare() only constructs the
        # common water and warm state. Each trial applies its own restart.
        if salt_start is not None:
            raise ValueError("a common replay cannot include a forecast salt start")
        raise Ready(shadow_transport.prepare(*args, **kwargs))

    with patch.object(shadow_transport, "solve", cache), patch.object(operate, "series_on_steps", relocate):
        try:
            try:
                shadow.run(cfg, work / "run", 21, region_dir=region)
            except shadow.DryCarriedRiver as exc:
                assert exc.reach in cfg["shadow"]["retry_native_inflow"]
                shadow.run(cfg, work / "run", 21, region_dir=region, native_inflow=exc.reach)
        except Ready as ready:
            return ready.args[0]
    raise RuntimeError("water preparation failed")


def trial(work, prepared, days, ledger):
    g = prepared.grid
    digest = water_hash(prepared.water)
    settings = Path(__file__).with_name("selection.md").read_text(encoding="utf-8").split("```json")[1]
    sites = json.loads(settings.split("```")[0])
    with np.load(work / "base.npz") as base:
        assert digest == str(base["water_hash"])
        history, times = base["ec"], base["times"]
    for name, stations in (("both", sites), ("south", sites[:2]), ("marsh", sites[2:])):
        data, audit = {}, {}
        for day in days:
            t = ISSUES[day]
            first = (t - g.t0) // g.dt
            last = min(first + 120 * 12, prepared.water.records - 1)
            # Only load the state created by free() in this new, private directory.
            with (work / f"state-{day}.pkl").open("rb") as f:
                tr = pickle.load(f)
            assert np.array_equal(mean_ec(tr), history[first])
            current = tr.mass()
            prior = slice(first-300, first+1)
            report = initialize(g, tr, times[prior], history[prior], stations, issued(ledger, t))
            assert abs(tr.mass() - current - report["added"]) < 1e-8 * current
            rows = []
            port = 0.

            def tally(i, state, *_):
                nonlocal port
                port += junction_flux(g, prepared.water, i, state)
                if (i-first) % 12 == 0:
                    v = mean_ec(state)
                    assert np.isfinite(v).all() and np.min(v) > 0
                    rows.append(v)

            _, _, _, check = qd.run(prepared.water, prepared.sources, g, first, last, [], start=tr,
                                    every=last+1, tally=tally)
            reconcile(check, port)
            data[str(day)] = np.array(rows)
            audit[str(day)] = dict(gauges=report["gauges"], added=report["added"], before=current, solver=check)
        assert digest == water_hash(prepared.water)
        np.savez(work / (name + ".npz"), audit=json.dumps(audit), **data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for param in ("region", "case", "ledger", "work"):
        parser.add_argument(param, type=Path)
    args = parser.parse_args()
    days = {"20261202T0023Z": range(11, 15), "20261220T0800Z-asof": range(20, 26)}[args.case.name]
    args.work.mkdir(mode=0o700)
    water = prepare(args.region, args.case, args.work)
    free(args.work, water, days)
    trial(args.work, water, days, args.ledger)
