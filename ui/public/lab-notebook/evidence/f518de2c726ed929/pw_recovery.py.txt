"""Resolve the identifiers of the extra starts and test cautious fallback states."""

import numpy as np

from pw_follow import verify
from pw_guard import forecasts, one
from pw_lock import transfer
from pw_source import DAY, SETS, H, iso, read, save
from pw_unpaired import telemetry

PLAN = {
    "recovery-plan.md": "e27fb0ae33445c95eb2dee0361167ea1fbfc9b2bfa97f047621725810b444329"
}


def missing(tag, mode):
    t, issuance, paired, readings, _ = telemetry(tag, mode == "civil")
    shift = 12 if mode == "noon" else 0
    age = int(mode in ("civil", "embargo"))
    issuance = issuance + H * shift
    launch = issuance[issuance + 14 * DAY <= t[-1]]
    idx = np.searchsorted(t, launch)
    initial = idx[:, None] - age + np.arange(-47, 1)
    valid_o = np.isfinite(readings[:, 1, initial]).all(axis=(0, 2))
    valid_pair = np.isfinite(paired[:, :, initial]).all(axis=(0, 1, 3))
    extra = valid_o & ~valid_pair
    rec = read("gap-" + tag)["oxygen"][mode]
    assert len(launch) == rec["in_period"] and rec["paired"] == valid_pair.sum()
    assert rec["oxygen"] == valid_o.sum()
    starts = initial[extra]
    assert (t[starts] <= launch[extra, None]).all()
    future = idx[extra, None] + np.arange(1, 337)
    assert (t[future] > launch[extra, None]).all()
    ledger = {"times": [iso(v) for v in launch[extra]], "ages": [], "pre_issue": []}
    if not extra.any():
        assert rec["extra"] == []
        return ledger
    x = readings[:, 1, starts].transpose(1, 0, 2)
    # Current fallback is only defined with paired local history.
    # For distant recovery use the trailing daily upstream mean plus a
    # robust simultaneous site offset. No assumption about return time.
    support = np.isfinite(paired[:, :, starts]).all(axis=(0, 1))
    f = forecasts(x, age)
    last = []
    proxy = []
    for k, prior in enumerate(support):
        assert prior.any()
        recent = np.flatnonzero(prior)[-1]
        offset = np.median((x[k, 0] - x[k, 1])[prior])
        last.append(x[k, 0, recent])
        proxy.append(np.clip(x[k, 1, -24:].mean() + offset, 0.0, 30.0))
        ledger["ages"].append(47 - recent + age)
        ledger["pre_issue"].append(
            {
                "paired_hours": prior.sum(),
                "raw_below6": (x[k, 0] < 6).sum(),
                "raw_latest_below6": x[k, 0, -1] < 6.0,
                "status": "Unresolved local measurement. Check instruments.",
            }
        )
    for k, v in (("last_paired", last), ("proxy", proxy)):
        f[k] = np.repeat(np.array(v)[:, None], 336, axis=1)
    for title, target in (("paired", paired), ("raw", readings)):
        result = one(f, target[0, 1, future], t[future])
        for k in ("hold", "bounded", "pulse"):
            known = rec["extra"].get(title, rec["extra"]["raw"])[k]
            assert result[k] == known
        ledger[title] = {
            k: {
                "short": v["scores"]["short"],
                "day14": v["scores"]["day14"],
                "all": v["scores"]["hour"],
                "screen": v["low6"],
            }
            for k, v in result.items()
        }
    return ledger


if __name__ == "__main__":
    transfer()
    verify()
    save(
        "recovery",
        {
            "plans": PLAN,
            "support": {
                tag: {
                    mode: missing(tag, mode)
                    for mode in ("base", "embargo", "civil", "noon")
                }
                for tag in SETS
            },
        },
    )
