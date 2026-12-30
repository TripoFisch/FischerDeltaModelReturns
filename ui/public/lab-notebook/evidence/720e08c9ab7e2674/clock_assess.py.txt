"""Separate conditional clock estimates from their observed station and reach errors."""

import json
import sys
from pathlib import Path

import numpy as np
from clock_phase import pairs, wrap
from freeze_shape import OLD, PRIOR, controls, digest, read
from front import CASES, PIN
from grade_transfer import FIRST
from verify_delivery import write_rows

HERE = Path(__file__).resolve().parent
ROUTES = "aeb11aa34c13b8e42a23c1fe268b71da854ec3b39f4b617a1367f2fc4f26c98b"
KEYS = ("raw", "continuous", "midpoint", "moving", "taper")
BANDS = {"five": slice(0, 480), "later": slice(480, None)}


def load(source):
    assert digest(HERE / "routes.json") == ROUTES
    idx = controls()[0]
    reg = PRIOR.parent / "bay_depth_test_20261229/launches.json"
    assert digest(reg) == PIN
    records = json.loads(reg.read_bytes())["receipts"]
    phase = json.loads(
        (HERE.parent / "salt_clock_transition_20261230/receipts.json").read_bytes()
    )
    timing = json.loads(
        (HERE.parent / "salt_pulse_latency_20261230/receipts.json").read_bytes()
    )
    outputs = {}
    for c in CASES:
        key = "now-" + c
        r = phase[key]
        assert r["prior"] == timing[key]["lock"]
        f = read(source / (key + ".npz"), r["lock"])
        train = read(OLD / "form" / (c + "-train.npz"), records[c]["train"])
        raw = read(OLD / "form" / (c + "-field.npz"), records[c]["field"])["base"]
        assert train["t"][-1] + 900 == f["t"][0] and np.all(np.diff(train["t"]) == 900)
        shifts = np.zeros(43)
        for h in timing[key]["shifts"]:
            shifts[h["index"]] = -7.5 * (h["wave"] + h["limb"])
        outputs[c] = (f, raw, shifts, train["y"][-299:])
    for c, (f, raw, shifts, past) in outputs.items():
        y = read(OLD / "proof" / (c + "-match.npz"), idx["cases"][c]["target"])
        np.testing.assert_array_equal(f["t"], y["t"])
        np.testing.assert_array_equal(raw, y["base"])
        yield (
            c,
            idx["stations"],
            past,
            shifts,
            {"obs": y["y"], "raw": raw, **{k: f[k] for k in KEYS[1:]}},
        )


def row_compare(measured, estimates, shift):
    rows = []
    for k, p in zip(KEYS, estimates, strict=True):
        good = p["stable"] and measured["stable"]
        delta = float(wrap(p["lag"] - measured["lag"]))
        cc = None
        if measured["shift"] is not None and p["shift"] is not None:
            cc = p["shift"] - measured["shift"]
        rows.append(
            {
                "method": k,
                "estimated_shift": shift,
                "error": delta,
                "increment_error": cc,
                "reliable": good,
                **p,
            }
        )
    return rows


def compact(records):
    out = {}
    for band in BANDS:
        for group in ("all", "earlier", "transfer"):
            all_rows = [
                t for t in records if t["band"] == band and group in ("all", t["group"])
            ]
            for label in ("all", *sorted({r["label"] for r in all_rows})):
                rows = [r for r in all_rows if label in ("all", r["label"])]
                blocks = [
                    rows[i : i + len(KEYS)] for i in range(0, len(rows), len(KEYS))
                ]
                reliable = [q for q in blocks if all(v["reliable"] for v in q)]
                assert all(tuple(v["method"] for v in q) == KEYS for q in blocks)
                if not reliable:
                    continue
                vals = np.array([[r["error"] for r in q] for q in reliable])
                aim = np.array([q[1]["estimated_shift"] for q in reliable])
                eligible = (abs(aim) > 1.0e-5) & (abs(vals[:, 1]) > 1.0e-5)
                inc = [
                    q[1]["increment_error"]
                    for q in reliable
                    if q[1]["increment_error"] is not None
                ]
                stats = {
                    "supported": len(reliable),
                    "records": len(blocks),
                    "mae": np.mean(abs(vals), axis=0).tolist(),
                    "median_signed": np.median(vals, axis=0).tolist(),
                    "increment_control": float(np.median(inc)) if inc else None,
                    "increments": len(inc),
                    "intended": int(eligible.sum()),
                    "direction": int(np.sum(eligible & (aim * vals[:, 1] < 0))),
                    "improved": np.sum(
                        abs(vals) < abs(vals[:, 1:2]) - 1.0e-5, axis=0
                    ).tolist(),
                }
                out[f"{band}_{group}_{label}"] = stats
                if (
                    group == "all"
                    and label
                    in (
                        "all",
                        "EMM",
                        "MAL",
                        "RVB",
                        "SSI",
                        "CSE",
                        "ANH",
                        "JER",
                        "PCT",
                        "PCT-MAL",
                        "MAL-CSE",
                        "CSE-EMM",
                        "CSE-ANH",
                        "EMM-RVB",
                        "ANH-JER",
                        "CSE-SSI",
                        "SSI-EMM",
                    )
                ) or label == "all":
                    print(
                        band,
                        group,
                        label,
                        len(reliable),
                        len(blocks),
                        *[round(x, 1) for x in stats["mae"]],
                        "bias",
                        round(stats["median_signed"][1], 1),
                        "dir",
                        stats["direction"],
                        stats["intended"],
                    )
    return out


def assess(source, dest):
    sites, spans, measured = [], [], []
    paths = json.loads((HERE / "routes.json").read_bytes())["routes"]
    for case, names, past, shifts, data in load(source):
        info = {"case": case, "group": "earlier" if case in FIRST else "transfer"}
        for band, sl in BANDS.items():
            for j, name in enumerate(names):
                matrix = np.column_stack(
                    [a[sl, j] for k in KEYS for a in (data["obs"], data[k])]
                )
                result = pairs(matrix)
                if not result:
                    continue
                zero = {"stable": True, "lag": 0.0, "shift": 0}
                for r in row_compare(zero, result, float(shifts[j])):
                    sites.append({**info, "label": name, "band": band, **r})
        for route in paths:
            a, b = (names.index(route[k]) for k in ("a", "b"))
            meta = {**info, "label": route["a"] + "-" + route["b"]}
            before = pairs(past[:, [a, b]])
            if before:
                measured.append({**meta, "band": "prior", **before[0]})
            for band, sl in BANDS.items():
                matrix = np.column_stack([data[k][sl, [a, b]] for k in ("obs", *KEYS)])
                result = pairs(matrix)
                if not result:
                    continue
                measured.append({**meta, "band": band, **result[0]})
                for r in row_compare(
                    result[0], result[1:], float(shifts[b] - shifts[a])
                ):
                    spans.append({**meta, "band": band, **r})
    stats = {}
    for name, rows in (("site", sites), ("reach", spans), ("observed", measured)):
        print(name, len(rows))
        write_rows(dest / (name + ".csv"), rows)
        if name != "observed":
            stats[name] = compact(rows)
    (dest / "summary.json").write_text(
        json.dumps(stats, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    assess(Path(sys.argv[1]), Path(sys.argv[2]))
