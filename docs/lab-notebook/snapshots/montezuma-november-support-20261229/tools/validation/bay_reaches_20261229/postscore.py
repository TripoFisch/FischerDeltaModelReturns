"""Supplement verification without ever altering a historical analysis or hold."""

import os, sqlite3, json, sys, hashlib
import numpy as np
from sherman import SCR, save
from postcheck import public, stations, ISSUE, END, cdec
import region_review as r
from coupled import package


def late_archive(t, sites):
    path = package("nov02") / "gauges.sqlite"
    db = sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
    data = np.full((len(t), len(sites)), np.nan)
    for j, s in enumerate(sites):
        result = db.execute(
            """SELECT o.t,o.value,s.unit FROM obs o JOIN series s ON s.id=o.series_id
            WHERE s.source='cdec' AND s.site=? AND s.parameter='specific_conductance'
            AND o.t>? AND o.t<=? ORDER BY o.t""",
            (s, ISSUE, END),
        )
        for stamp, value, unit in result:
            assert unit == "uS/cm"
            if value is not None and stamp % 900 == 0:
                slot = (stamp - ISSUE) // 900 - 1
                assert t[slot] == stamp
                data[slot, j] = value
    db.close()
    return data, hashlib.file_digest(open(path, "rb"), "sha256").hexdigest()


def agency(t, sites):
    raw, source = public()
    data = np.full((len(t), len(sites)), np.nan)
    unscreened = data.copy()
    for j, s in enumerate(sites):
        rows = [raw[s][k] for k in sorted(raw[s])]
        cleaned = cdec.screen(rows, 1, 60000, 500.0)
        for dst, view in [(data, cleaned), (unscreened, rows)]:
            for v in view:
                slot = (v.t - ISSUE) // 900 - 1
                assert t[slot] == v.t
                dst[slot, j] = v.value
    source.update(
        screened_out=int(np.sum(np.isfinite(unscreened) & ~np.isfinite(data)))
    )
    return data, source


def joint(o, y):
    ok = np.isfinite(o) & np.isfinite(y)
    d = abs(o[ok] - y[ok])
    return dict(
        overlap=int(ok.sum()),
        conflicts=int((d > 0).sum()),
        maxchange=d.max() if len(d) else None,
        extra=int(np.sum(~np.isfinite(o) & np.isfinite(y))),
    )


def skill(x, y, mask):
    pairs = mask & np.isfinite(y) & np.isfinite(x)
    if pairs.sum() < 24:
        return None
    return r.pr.metrics(x[pairs], y[pairs])["rmse"]


def assess():
    sites = stations()
    with np.load(r.PRIOR / "nov19-observed.npz") as f:
        t, obs, hold, names = f["t"], f["actual"], f["hold"], f["names"].tolist()
    with r.read("nov19", "prior") as z:
        np.testing.assert_array_equal(t, z["t"])
        m = z["y"]
    assert t[0] == ISSUE + 900 and t[-1] == END and len(sites) == len(names) == 43
    arch, digest = late_archive(t, sites)
    current, public_report = agency(t, sites)
    # Original rows have absolute precedence. Do not count agreeing
    # duplicates as new evidence. Keep every disagreement visible.
    newer = np.where(np.isfinite(arch), arch, current)
    objective = np.where(np.isfinite(obs), obs, newer)
    rows = []
    for j, site in enumerate(sites):
        record = dict(code=site, station=names[j], excluded=2 <= j < 10)
        for k, x, y in (
            ("stored_later", obs, arch),
            ("stored_public", obs, current),
            ("later_public", arch, current),
        ):
            record.update(
                {k + "_" + measure: v for measure, v in joint(x[:, j], y[:, j]).items()}
            )
        for n, ref in (
            ("initial", obs),
            ("archive", arch),
            ("public", current),
            ("combined", objective),
        ):
            values = ref[:, j]
            record[n + "_n"] = int(np.isfinite(values).sum())
            record[n + "_rmse"] = skill(m[:, j], values, np.ones(len(t), bool))
            record[n + "_hold"] = skill(
                np.full(len(t), hold[j]), values, np.ones(len(t), bool)
            )
            if n != "initial":
                record[n + "_added"] = skill(m[:, j], values, ~np.isfinite(obs[:, j]))
        rows.append(record)
    r.csv_rows("recovered-sites", rows)
    ref = dict(
        start=ISSUE,
        end=END,
        archive_sha256=digest,
        json=public_report,
        common=dict(
            original_archive=joint(obs, arch),
            original_service=joint(obs, current),
            archive_service=joint(arch, current),
        ),
    )
    for n in ("initial", "archive", "public", "combined"):
        a = [v for v in rows if v[n + "_rmse"] is not None]
        b = [v for v in a if v["initial_rmse"] is None]
        ref[n] = dict(
            stations=len(a),
            mean_rmse=np.mean([v[n + "_rmse"] for v in a]),
            new_sites=[v["code"] for v in b],
            new_mean_rmse=np.mean([v[n + "_rmse"] for v in b]) if b else None,
            eligible_hold=sum(v[n + "_hold"] is not None for v in a),
            wins=sum(
                int(v[n + "_rmse"] < v[n + "_hold"])
                for v in a
                if v[n + "_hold"] is not None
            ),
        )
    np.savez_compressed(
        SCR / "extended-obs.npz",
        t=t,
        archive=arch,
        service=current,
        merged=objective,
        sites=sites,
    )
    save("recovered.json", ref)
    print(ref["common"])
    for k in ("initial", "archive", "public", "combined"):
        print(k, ref[k])


if __name__ == "__main__":
    assess()
