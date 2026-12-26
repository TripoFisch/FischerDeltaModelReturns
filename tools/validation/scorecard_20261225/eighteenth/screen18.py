"""Screen independent input coverage before retrieving held-out targets."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from unittest.mock import patch

import collect
import external
import numpy as np
import rhine
import rotterdam
from gates import read
from support import DATA, save

import period18
from baseline18 import run


def screen(download):
    assert json.loads(period18.path.with_name("frozen.json").read_bytes())["nl"]
    seen = [
        datetime.fromisoformat(read(f"nl_current_{p}")["start"]).date()
        - timedelta(days=1)
        for p in period18.OLD["nl"]
    ]
    import period15
    import period16
    import period17

    for lab, period in [
        ("seventeenth", period17),
        ("sixteenth", period16),
        ("fifteenth", period15),
    ]:
        folder = period18.path.parent.parent / lab / "evidence"
        for k, v in read("screen", folder).items():
            if not v.get("overlap"):
                seen.append(date.fromisoformat(period.PLAN[k]))
    selected = {}
    report = {}

    class Stop(Exception):
        pass

    f = rhine.forcing

    def check(p, t):
        try:
            a, *_ = f(p, t)
        except ValueError as exc:
            if exc.args[0][0] != "coverage":
                raise
            report[p] = {"missing": exc.args[0][1].tolist()}
            raise Stop() from None
        spin = a[4, :288]
        assert np.isfinite(spin).all()
        report[p] = {"deep_mean": float(spin.mean()), "spin_samples": len(spin)}
        if spin.mean() < 11000:
            # Count available samples only. Never score an incomplete window
            # or inspect model differences to choose its replacement.
            target = next(
                j for j in external.jobs() if j[0] == p + rotterdam.LEK + "chloride"
            )
            if download:
                collect.download(target)
            assert (collect.DATA / (target[0] + ".json")).exists()
            a = np.array(
                [
                    rhine.interpolate(rhine.gauge(p, rhine.LEK, z), t[289:], 600)
                    for z in (-250, -500, -700)
                ]
            )
            report[p]["coverage"] = (
                np.isfinite(np.vstack([a, a[2] - a[0]])).sum(1).tolist()
            )
        raise Stop()

    for p, day in period18.PLAN.items():
        start = date.fromisoformat(day)
        if any(abs((k - start).days) < 10 for k in seen):
            report[p] = {"overlap": True}
            continue
        with (
            patch.object(period18, "NL", {p: day}),
            period18.source("nl", p),
            patch.object(rhine, "forcing", check),
            patch.object(collect, "DATA", DATA / "eighteenth"),
        ):
            jobs = [
                j for j in external.jobs() if j[0] != p + rotterdam.LEK + "chloride"
            ]
            assert len(jobs) == 6 and all(rotterdam.LEK not in j[0] for j in jobs)
            if download:
                with ThreadPoolExecutor(3) as pool:
                    list(pool.map(collect.download, jobs))
            assert all((collect.DATA / (j[0] + ".json")).exists() for j in jobs)
            try:
                run(p, "current")
            except Stop:
                pass
        print(p, report[p], flush=True)
        if min(report[p].get("coverage", [0])) >= 1152 * 0.9:
            selected[p] = day
            seen.append(start)
            if len(selected) == 2:
                break
    save("screen", report)
    if download:
        period18.path.write_text(json.dumps(selected, indent=2) + "\n")
    else:
        assert selected == period18.NL
    assert len(selected) == 2, selected


if __name__ == "__main__":
    screen("download" in sys.argv)
