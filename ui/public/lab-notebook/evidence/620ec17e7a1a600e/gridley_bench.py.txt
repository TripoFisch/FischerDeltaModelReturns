"""Matched hourly forecast replays and independent nominal-time controls."""

import sys

import numpy as np

from gridley_history import NOMINAL, TARGET, observed, past
from gridley_issued import groups
from gridley_metrics import MAIN, OP, by_case, daily, influence, matched, mini, scalar
from gridley_predict import FIXED, SOURCES, free_predictions, joined, managed, raw
from gridley_sources import DATES, H, read, save, time0

SENSITIVITIES = {
    "main": {},
    "civil": {"civil": True},
    "omit_extra": {"omitted": 2},
    "screen": {"screen": True},
    "instrument_lower": {"scale": 0.95},
    "instrument_higher": {"scale": 1.05},
    "verification_lower": {"truth_scale": 0.95},
    "verification_higher": {"truth_scale": 1.05},
}


def cycle(group, tag, omitted=1, civil=False, scale=1.0, screen=False, truth_scale=1.0):
    t = time0(tag)
    hist = past(group, t, omitted, civil, scale, screen)
    q, _age = hist.last("GRL20")
    base = {
        "start": tag,
        "y": observed(group, t, civil, truth_scale, screen),
        "base": q,
    }
    return base, hist


def initial(group, nominal=False, options=None):
    d = read("kernels")
    settings = dict(options or {})
    if nominal:
        settings["omitted"] = NOMINAL
    out = []
    for tag in DATES[group]:
        row, h = cycle(group, tag, **settings)
        row["f"] = free_predictions(h, d)
        out.append(row)
    return out


def select(rows):
    keys = list(rows[0]["f"])
    eligible = [k for k in keys if k not in ("hold", "mean24")]
    assert all(v["start"].startswith("2023") for v in rows)
    panel = matched(rows, keys, ("all",))["all"]
    assert len({v["n"] for v in panel.values()}) == 1 and panel["hold"]["n"] > 0
    scores = {k: v["rmse"] for k, v in panel.items()}
    choice = min(eligible, key=scores.get)
    return {
        "period": "2023",
        "rmse": scores,
        "selected": choice,
        "managed_2023": None,
        "fallback_offset": "decay7",
        "fallback_gate": "gate6",
    }


def names():
    return read("choices")["selected"], read("lag-selection")["selected"]


def choices(rows):
    win, lag = names()
    keys = list(rows[0]["f"])
    focus = list(dict.fromkeys(["hold", "three", lag, win]))
    return {
        "native_support": matched(rows, keys, MAIN, False),
        "common_support": matched(rows, focus, OP),
        "per_issue": by_case(rows, focus),
        "omissions": influence(rows, focus),
        "days": daily(rows, focus),
    }


def assemble(group, source, options=None):
    d = read("kernels")
    win, lag = names()
    rows = []
    details = {}
    tails = []
    for tag in DATES[group]:
        start = time0(tag)
        base, h = cycle(group, tag, **(options or {}))
        q, age = h.last("GRL20")
        a = raw(group, tag, source)
        end = int(np.isfinite(a[1:]).sum())
        details[tag] = {
            "hours": end,
            "first": start + H if end else None,
            "last": start + end * H if end else None,
            "last_measurement": scalar(q),
            "age_h": age,
            "provider_anchor": scalar(a[0]),
        }
        if not end:
            continue
        branches = managed(a, h, d)
        free = free_predictions(h, d)
        nominal = {"omitted": NOMINAL, "civil": h.civil}
        for key in ("scale", "screen"):
            if key in (options or {}):
                nominal[key] = options[key]
        earlier = past(group, start, **nominal)
        peer = free_predictions(earlier, d)
        keep = np.isfinite(a[1:])
        for key, value in {
            "launch_route": free[win],
            "launch_packet": free[lag],
            "notice_route": peer[win],
            "notice_packet": peer[lag],
            "notice_hold": peer["hold"],
        }.items():
            branches[key] = np.where(keep, value, np.nan)
        row = dict(base, f=branches)
        rows.append(row)
        if end < len(TARGET):
            tail = TARGET > end
            latest = joined(a, q)
            other = {
                "held_after_join": latest,
                "hold": free["hold"],
                "route": free[win],
            }
            tails.append(
                dict(base, f={k: np.where(tail, v, np.nan) for k, v in other.items()})
            )
    return rows, details, tails


def provider(group, source):
    rows, details, tails = assemble(group, source)
    if not rows:
        return {"issues": details, "support": 0}
    every = list(rows[0]["f"])
    focal = list(FIXED) + ["launch_route", "launch_packet"]
    fair = ("raw", "notice_hold", "notice_route", "notice_packet")
    stale = ("raw", "hold", "joined", "fresh_upstream", "fresh_agency", "fresh_half")
    fair_rows = [dict(r, base=r["f"]["notice_hold"][0]) for r in rows]
    return {
        "issues": details,
        "support": len(rows),
        "variants": matched(rows, every, MAIN, False),
        "common": matched(rows, focal, OP),
        "days": daily(rows, focal),
        "issues_focus": by_case(rows, focal),
        "omissions": influence(rows, focal),
        "freshness": by_case(rows, stale),
        "agency_start": matched(fair_rows, fair, OP),
        "agency_cases": by_case(fair_rows, fair),
        "held_beyond_provider": matched(tails, list(tails[0]["f"]), MAIN)
        if tails
        else None,
    }


def products(group):
    output = []
    for tag in DATES[group]:
        row, _ = cycle(group, tag)
        paths = {s: raw(group, tag, s)[1:] for s in SOURCES}
        if not all(np.isfinite(v).any() for v in paths.values()):
            continue
        output.append(dict(row, f=paths))
    return (
        {"issues": [r["start"] for r in output], "scores": matched(output, SOURCES, OP)}
        if output
        else None
    )


def stress(group):
    win, lag = names()
    checks = {}
    for label, options in SENSITIVITIES.items():
        free = initial(group, options=options)
        focus = list(dict.fromkeys(["hold", "three", lag, win]))
        z = {"launch": mini(free, focus, MAIN)}
        for source in ("det", "mean"):
            rows, _, _ = assemble(group, source, options)
            z[source] = mini(rows, list(FIXED) + ["launch_route"]) if rows else None
        checks[label] = z
    return checks


def main(mode):
    for group in groups(mode):
        free = initial(group)
        if group == "2023":
            save("choices", select(free))
        local = choices(free)
        early = choices(initial(group, True))
        save("independent-" + group, {"launch": local, "agency_cutoff": early})
        save(
            "products-" + group,
            {"paired": products(group), **{k: provider(group, k) for k in SOURCES}},
        )
        save("stress-" + group, stress(group))
        print(
            group,
            names(),
            {
                k: round(float(v["rmse"]), 2)
                for k, v in local["common_support"]["all"].items()
                if v["n"]
            },
        )


if __name__ == "__main__":
    main(sys.argv[1])
