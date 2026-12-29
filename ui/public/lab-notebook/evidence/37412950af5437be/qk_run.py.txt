"""Fit from spring 2024 only, apply to all five archived autumns."""

import sys

from qk_data import calibrate, inputs
from qk_delay import model
from qk_metrics import align, compare, gates, screen
from qk_source import YEARS, check, read, save


def evaluate(y):
    setting = read("choice")
    x, z = inputs(y, "main")
    p, s = model(x, setting)
    primary = compare(y, x, z, p)
    align(y, primary["full"])
    a = screen(x, z, p)
    clocks = {}
    for mode in ("civil", "embargo"):
        u, b = inputs(y, mode)
        m, count = model(u, setting)
        brief = {k: m[k] for k in ("volume", "now", "mean", "fixed", "shallow")}
        clocks[mode] = {
            "full": compare(y, u, b, brief)["full"],
            "support": count["volume"],
        }
    checks = gates(y, primary, s, a, clocks)
    save(f"errors-{y}", primary)
    save(f"alerts-{y}", a)
    save(
        f"support-{y}",
        {"start": x["start"], "timing": s, "clocks": clocks, "gates": checks},
    )
    print(y, s["volume"], checks["all"], flush=True)


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "fit":
        check("pre")
        setting = calibrate()
        save("choice", setting)
        print(setting)
    elif mode == "evaluate":
        check("chosen")
        for y in YEARS:
            evaluate(y)
    else:
        raise RuntimeError("unexpected action")
