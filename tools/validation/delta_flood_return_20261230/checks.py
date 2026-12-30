"""Check paired synthetic water budgets and compare storage at common sample times."""

import json
import hashlib
import sys
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent


def load(folder, name):
    return json.loads((folder / (name + ".json")).read_bytes())


def key(row):
    return tuple(row[k] for k in ("scheme", "link", "bed", "wave", "dt"))


def results(folder):
    pairs = load(folder, "balance")
    table = {}
    for method, rows in pairs.items():
        assert len(rows) == 208
        standard = {key(r): r for r in rows if r["path"] == "standard"}
        workspace = {key(r): r for r in rows if r["path"] == "workspace"}
        assert len(standard) == len(workspace) == 104
        assert standard.keys() == workspace.keys()
        for k, r in standard.items():
            assert (
                r["steps"] == r["planned"] and r["min_m3"] >= 0 and r["cell_m3"] < 1e-8
            )
            w = workspace[k]
            assert (
                w["steps"] == w["planned"] and w["min_m3"] >= 0 and w["cell_m3"] < 1e-8
            )
            for label in (
                "misses",
                "max_m3",
                "cell_m3",
                "net_m3",
                "high_m3",
                "end_m3",
                "in_m3",
                "out_m3",
                "max_q",
            ):
                assert abs(r[label] - w[label]) < 1e-7, (k, label, r[label], w[label])
        table[method] = {}
        for wave in ("tide", "pulse"):
            a = [r for r in standard.values() if r["wave"] == wave]
            table[method][wave] = dict(
                runs=len(a),
                cases_with_mismatch=sum(r["misses"] > 0 for r in a),
                misses=sum(r["misses"] for r in a),
                steps=sum(r["steps"] for r in a),
                iterations=sum(r["iterations"] for r in a),
                **{
                    k: max(r[k] for r in a)
                    for k in ("max_m3", "net_m3", "cell_m3", "max_q")
                },
            )
        if method == "current":
            assert max(r["max_m3"] for r in rows) < 1e-7
            assert max(r["net_m3"] for r in rows) < 1e-6
            assert all(
                a == b
                for a, b in zip(pairs["original"], rows, strict=True)
                if a["misses"] == 0
            )
    data = load(folder, "timing")
    base = {key(r): r for r in data["current"]}
    tests = {}
    for method, rows in data.items():
        assert len(rows) == 104 and len({key(r) for r in rows}) == 104
        assert all(
            r["steps"] == r["planned"] and len(r["sample_m3"]) == 12 for r in rows
        )
        summary = {}
        for r in rows:
            k = key(r)
            fine = base[k[:-1] + (5,)]
            v = r["sample_m3"]
            ref = fine["sample_m3"]
            e = [abs(x - y) for x, y in zip(v, ref, strict=True)]
            # The sine rises over the first and final quarter cycle.
            stats = dict(
                mae_m3=fmean(e),
                peak_m3=abs(max(v) - max(ref)),
                rise_m3=fmean(e[:3] + e[9:]),
                fall_m3=fmean(e[3:9]),
                flow_ratio=r["max_q"] / max(1e-12, base[k]["max_q"]),
                max_m3=r["max_m3"],
                net_m3=r["net_m3"],
            )
            for group in (r["scheme"], r["link"], "all"):
                summary.setdefault((group, r["dt"]), []).append(stats)
        tests[method] = {}
        for (group, dt), stats in summary.items():
            tests[method].setdefault(group, {})[str(dt)] = {
                k: (max if k in ("flow_ratio", "max_m3", "net_m3") else fmean)(
                    s[k] for s in stats
                )
                for k in stats[0]
            }
    return dict(balance=table, timing=tests)


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    table = results(folder)
    report = load(HERE, "summary")
    sources = load(HERE, "sources")
    assert table == report
    assert load(folder, "sources") == sources
    assert (
        sources["current"]["driver.rs"]
        == hashlib.sha256((HERE / "driver.rs").read_bytes()).hexdigest()
    )
    for method, expect in [("original", 86), ("storage", 82), ("current", 0)]:
        assert sum(r["misses"] for r in table["balance"][method].values()) == expect
    for method in ("implicit", "mean"):
        a = table["timing"][method]["all"]
        assert a["60"]["flow_ratio"] > 2.0
        assert a["300"]["peak_m3"] < table["timing"]["current"]["all"]["300"]["peak_m3"]
        assert a["60"]["peak_m3"] > table["timing"]["current"]["all"]["60"]["peak_m3"]
    for rows in load(folder, "timing").values():
        assert all(
            r["min_m3"] >= 0
            and max(r[k] for k in ("net_m3", "max_m3", "cell_m3")) < 1e-6
            for r in rows
        )
    print("624 paired network runs and 312 time resolution runs checked.")


if __name__ == "__main__":
    assert __debug__
    main()
