"""Audit strict ordering after converting elapsed times back from a reference epoch."""

import numpy as np

from mouth_grid import LAB, digest, freeze, read, save

TOL = 1.0e-9


def parse(text):
    report = {}
    for raw in text.splitlines():
        (
            hand,
            x,
            y,
            code,
            mode,
            end,
            back,
            turn,
            dt,
            _first,
            enter,
            target,
            actual,
            expected,
            dest,
            offset,
            net,
            bay,
            residual,
        ) = raw.split()
        if mode == "closed":
            continue
        tag = f"{code}/{mode}/{end}/{back}/{turn}/{dt}"
        assert tag not in report
        solver, arrival, matched, fidelity, net, bay, enter = map(
            float, (hand, actual, offset, residual, net, bay, enter)
        )
        valid = (
            int(expected) == int(dest)
            and net == 1.0
            and bay == 2.0
            and fidelity < 1.0e-9
            and solver > enter > 0.0
        )
        result = {
            "back": back == "true",
            "turn": turn == "true",
            "dt": float(dt),
            "entered": enter,
            "event": solver,
            "sample": arrival,
            "expected": int(expected),
            "destination": int(dest),
            "target": float(target),
            "position": [float(x), float(y)],
            "received": net,
            "bay": bay,
            "mass_error": fidelity,
            "gap": arrival - float(target),
            "strict": valid and arrival >= solver,
            "ok": valid and arrival + TOL >= solver,
            "offset": matched,
        }
        report[tag] = result
    assert len(report) == 288
    return report


def source():
    path = LAB / "events.tsv"
    ref = read("arrival")
    assert digest(path) == ref["private"]
    return path.read_text()


def main():
    key = freeze("rounding")
    rows = parse(source())
    different = {}
    for tag, r in rows.items():
        if r["strict"] != r["ok"]:
            gap = r["event"] - r["sample"]
            assert r["back"] and 0 < gap <= 4 * np.spacing(7200.0)
            different[tag] = {**r, "difference_s": gap}
    values = {
        "identity": key,
        "different": different,
        "count": len(rows),
        "strict": sum(r["strict"] for r in rows.values()),
        "ok": sum(r["ok"] for r in rows.values()),
    }
    print(values["count"], values["strict"], values["ok"], list(different))
    save("rounding", values)


if __name__ == "__main__":
    main()
