"""Re-solve the prior terminal volume dynamically, with no later stage in the objective."""

import math
from scipy.optimize import brentq

from outlet_sources import HERE, read, emit, intervals, sha
from water_balance import records, storage
from outlet_laws import SOURCES, LAWS, CAP, FIXED, forcing, advance


def calibrate(prior, r, curve, law, sink, step=1800.0):
    """Bracket pressure or inward supply. Record dry or unreachable fits."""

    def residual(c):
        state = advance(curve, r["begin_m3"], r["begin_m"], prior, law, c, step, sink)
        return r["end_m3"] - state["end_m3"]

    lower = 0.0 if law in LAWS else 1.0e-10
    upper = 1.0
    a = residual(lower)
    b = residual(upper)
    increasing = law not in LAWS
    sign = 1.0 if increasing else -1.0
    flags = []
    if sign * a > 0:
        result = lower
        flags.append("minimum scale")
    else:
        while b * sign < 0.0 and upper < 1024.0:
            upper *= 2.0
            b = residual(upper)
        if sign * b < 0:
            flags.append("maximum trial")
            result = upper
        else:
            result = brentq(residual, lower, upper, xtol=1e-10)
    assert (b - a) * sign >= -1.0e-5
    gap = residual(result)
    if not flags:
        assert abs(gap) < 1.0
    return result, gap, flags


def run():
    curve = storage()
    area = read(HERE / "budget.json")["full_area_m2"]
    old = read(HERE / "flow.json")
    former = [dict(zip(old["columns"], row, strict=True)) for row in old["forecasts"]]
    output = [
        r
        for r in former
        if r["case"] == "primary" and r["law"] in ("fixed", "previous", "gross")
    ]
    fit = []
    for source in SOURCES:
        series = {a: forcing(a, b, source, "primary", area) for a, b in intervals()[:3]}
        for r in records()[:4]:
            prior, future = series[r["a"]], series[r["b"]]
            next_day = next(b for a, b in intervals() if a == r["b"])
            for law in ("curve", "power", *LAWS):
                for scale in (FIXED, CAP) if law in LAWS else (FIXED,):
                    c, gap, flags = calibrate(prior, r, curve, law, scale)
                    name = law + ("_large" if scale == CAP else "")
                    main, refined = [
                        advance(
                            curve,
                            r["end_m3"],
                            r["begin_m"],
                            future,
                            law,
                            c,
                            step,
                            scale,
                        )
                        for step in (1800.0, 900.0)
                    ]
                    fine_prior = advance(
                        curve, r["begin_m3"], r["begin_m"], prior, law, c, 900.0, scale
                    )
                    assert main["end_m3"] >= 0 and math.isfinite(gap)
                    fit.append(
                        dict(
                            training=r["phase"],
                            target=next_day,
                            source=source,
                            law=name,
                            solved_scale=c,
                            training_error_m3=gap,
                            fine_training_error_m3=r["end_m3"] - fine_prior["end_m3"],
                            transfer_step_difference_m=main["end_m"] - refined["end_m"],
                            boundary=flags,
                        )
                    )
                    output.append(
                        dict(
                            training=r["phase"],
                            target=next_day,
                            source=source,
                            case="primary",
                            law=name,
                            scale=c,
                            static_error_m3s=None,
                            dynamic_error_m3s=gap / r["seconds"],
                            fine_m3=refined["end_m3"],
                            fine_m=refined["end_m"],
                            **main,
                        )
                    )
    assert len(output) == 88 and len(fit) == 64
    emit(
        dict(
            training=fit,
            columns=old["columns"],
            forecasts=[[row[k] for k in old["columns"]] for row in output],
            references=sha(HERE / "flow.json"),
            interpretation="Earlier dynamic volume fit only. Failed cases retain the tested edge. No assignment to real equipment.",
        ),
        "dynamic",
    )
    for law in sorted({r["law"] for r in fit}):
        cases = [r for r in fit if r["law"] == law]
        failures = [r for r in cases if r["boundary"]]
        successes = [r for r in cases if not r["boundary"]]
        print(
            law,
            len(failures),
            "failed, maximum fitting and refinement errors",
            max([abs(r["training_error_m3"]) for r in successes] or [None]),
            max(abs(r["transfer_step_difference_m"]) for r in cases),
        )


if __name__ == "__main__":
    run()
