"""Per-lead support, retaining the original 24-hour-support panels separately."""

import sys

from gridley_issued import groups
from gridley_packet import analyze, section
from gridley_release import LEADS, evaluate
from gridley_sources import read, save
from gridley_wave import bench


def main(mode):
    for group in groups(mode):
        z = {
            "packet": analyze(group, section(), True),
            "wave": bench(group, by_lead=True),
            "lag": evaluate(group, read("kernels"), True),
        }
        old = {
            "packet": read("packet-" + group),
            "wave": read("wave-" + group)["fixed"],
            "lag": read("pulse-" + group),
        }
        comparison = {}
        for name, v in z.items():
            if name == "wave" and not v["eligible"]:
                continue
            a = old[name]
            support = {}
            for h in LEADS:
                support[h] = {}
                for focus in ("pulse", "quiet"):
                    current = v["leads"][h][focus]["hold"]
                    original = a["leads"][str(h)][focus]["hold"]
                    support[h][focus] = {"n": current["n"], "common_day": original["n"]}
                    assert current["n"] >= original["n"]
                    if h == 24:
                        assert current == original
            comparison[name] = support
        save("endpoints-" + group, dict(z, support=comparison))
        v = z["wave"]["leads"][3]
        print(
            group,
            [
                (
                    k,
                    s["hold"]["n"],
                    [round(float(r["rmse"]), 1) for r in s.values() if r["n"]],
                )
                for k, s in v.items()
                if k.startswith("pulse")
            ],
        )


if __name__ == "__main__":
    main(sys.argv[1])
