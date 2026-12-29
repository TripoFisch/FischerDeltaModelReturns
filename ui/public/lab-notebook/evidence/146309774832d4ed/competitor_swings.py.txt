"""Locate competitor crossings and quantify the influence of the two probes."""

import os
import hashlib
from pathlib import Path
from collections import Counter
import numpy as np
import paired_review as p
from dilution import ARMS, PROBES


def retrieve(c, ev, t, ix):
    if "reused" in ev:
        source = p.get(c, ev["reused"])
    else:
        path = (
            Path(os.environ["RESEARCH"])
            / "hypothesis"
            / c
            / "sensitivity"
            / (ev["sha"] + ".npz")
        )
        assert hashlib.sha256(path.read_bytes()).hexdigest() == ev["digest"]
        assert ev["minimum"] >= 0 and abs(ev["residual"]) < 1e-6
        source = np.load(path)
    with source as z:
        assert np.array_equal(t, z["t"])
        return z["y"][:, ix]


def pathway(a, h):
    power = a @ a
    start = h[abs(a) > 1.0]
    return dict(
        first=float(start[0]) if len(start) else None,
        mean=a.mean(),
        rms=np.mean(a * a) ** 0.5,
        first_day_share=float(a[h <= 25] @ a[h <= 25] / power) if power > 0 else None,
    )


def review():
    names, pairs, proof = p.qual.verify()
    assert len(proof) == 53
    output = {}
    for key in ARMS:
        table = output[key] = {}
        for mode, ch in PROBES[:2]:
            tag = mode + str(ch)
            title = f"probe{ch}-{key}-robust-{mode}-"
            files = p.read(p.HERE / (title + "index.json"))
            verified = p.read(p.HERE / (title + "summary.json"))[tag]["matched"]
            panels = table[tag] = {}
            for band in ("whole", "five"):
                end = p.qual.BANDS[band][1]
                rows = panels[band] = []
                for c, (t, o, d, hold, ix) in pairs.items():
                    h = (t - t[0] + 900) / 3600
                    with p.get(c, "prior") as z:
                        ref = z["y"][:, ix]
                    with p.get(c, key) as z:
                        nominal = z["y"][:, ix]
                    ev = files[c][tag]
                    assert (
                        ev["candidate"] == key
                        and ev["channel"] == ch
                        and ev["direction"] == mode
                    )
                    a, b = [retrieve(c, ev[k], t, ix) for k in ("prior", "trial")]
                    for j, n in enumerate(names):
                        if n == p.EMM:
                            continue
                        ok = (h <= end) & np.isfinite(o[:, j]) & np.isfinite(d[:, j])
                        q, y = d[ok, j], o[ok, j]
                        z = dict(site=n, date=c, n=len(q), qual=p.metrics(q, y))
                        for label, f in (
                            ("control", a),
                            ("trial", b),
                            ("nominal", nominal),
                        ):
                            z[label] = p.compare(f[ok, j], q, y)
                        z["changed"] = bool(
                            (z["control"]["gain"] > 0) != (z["trial"]["gain"] > 0)
                        )
                        z["influence"] = pathway(b[ok, j] - nominal[ok, j], h[ok])
                        z["shared"] = pathway(a[ok, j] - ref[ok, j], h[ok])
                        rows.append(z)
                assert len(rows) == 21
                for j, label in enumerate(("control", "trial")):
                    assert (
                        sum(z[label]["gain"] > 0 for z in rows)
                        == verified[band]["wins"][j]
                    )
                    assert (
                        abs(
                            np.mean([z[label]["rmse"] for z in rows])
                            - verified[band]["rmse"][j]
                        )
                        < 1e-9
                    )
    p.save("competitor-swings.json", output)
    for tag in ("omit434", "low437"):
        for b in ("whole", "five"):
            changes = [r for v in output.values() for r in v[tag][b] if r["changed"]]
            print(
                tag, b, len(changes), Counter((r["date"], r["site"]) for r in changes)
            )
            for place in sorted({(r["date"], r["site"]) for r in changes}):
                subset = [r for r in changes if (r["date"], r["site"]) == place]
                print(
                    place[1],
                    round(subset[0]["control"]["gain"], 3),
                    [
                        round(f(r["trial"]["gain"] for r in subset), 3)
                        for f in (min, max)
                    ],
                    sum(r["trial"]["stable"] for r in subset),
                )
    print(
        "max shared",
        max(
            r["shared"]["rms"]
            for v in output.values()
            for b in v.values()
            for rows in b.values()
            for r in rows
        ),
    )


if __name__ == "__main__":
    review()
