"""Apply the archived score gates plus the six missed tides and subsequent crest."""

from unittest.mock import patch

import evaluate14
from gates import HERE as SEVEN
from gates import OUT, read

from period15 import NEW, OLD

PRIOR = SEVEN.parent / "fourteenth/evidence"


def score(group, method, extra=False, partial=False):
    with patch.object(evaluate14, "NEW", NEW), patch.object(evaluate14, "OLD", OLD):
        s = evaluate14.score(group, method, extra, partial)
    if group == "nl" and "feb24" in s["rows"]:
        pairs = [
            read("nl_current_feb24")["tides"],
            read("nl_cycle-4-17-20_feb24", PRIOR)["tides"],
            read("nl_" + method + "_feb24")["tides"],
        ]
        for a in pairs[1:]:
            evaluate14.phase_pairs(pairs[0], a)
        obs = [v[4] for v in pairs[0][-7:]]
        assert obs == [464, 439, 408, 891, 833, 1135, 1499]
        peaks = [[v[5] for v in t[-7:]] for t in pairs]
        err = [[abs(a - b) for a, b in zip(u, obs, strict=True)] for u in peaks]
        mae = [sum(v[:6]) / 6 for v in err]
        wins = sum(a < b for a, b in zip(err[2][:6], err[0][:6], strict=True))
        s["returning"] = {"observed": obs, "peaks": peaks, "mae": mae, "wins": wins}
        if mae[2] >= min(mae[:2]) or wins < 4:
            s["misses"].append("missing peaks")
        if max(0, peaks[2][-1] - obs[-1]) > max(0, peaks[1][-1] - obs[-1]):
            s["misses"].append("overshoot")
    s["qualified"] = bool(s["qualified"] and not s["misses"])
    return s


def show():
    for a in sorted(OUT.glob("nl_*_feb24.json")):
        m = a.stem.split("_")[1]
        s = score("nl", m, False, True)
        r = s["returning"]
        print(
            m,
            *[round(v["rmse"][2], 1) for v in s["rows"]["feb24"].values()],
            round(s["peaks"]["feb24"]["time"][1]),
            round(r["mae"][2]),
            r["wins"],
            [round(z) for z in r["peaks"][2]],
            s["misses"][:3],
        )


if __name__ == "__main__":
    show()
