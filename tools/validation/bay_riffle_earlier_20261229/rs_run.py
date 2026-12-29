"""Transfer the fixed methods, then separately inspect the observed timing."""

from rr_band import bands

from rs_comparison import checks, stress, summary
from rs_data import KEYS, panel, sample
from rs_exposure import exposure, shifts
from rs_fit import controls
from rs_model import predict
from rs_source import YEARS, check, read, save


def score(y, choice, errors):
    archive, meta = panel(y)
    x, z, s = sample(y, archive, "main")
    p, c = predict(y, x)
    b = {k: bands(z[k], controls(p[k], choice[k]), errors[k]) for k in KEYS}
    output = summary(y, x, z, p, c)
    warnings = exposure(y, x, z, p)
    gate = checks(output, c, warnings, b, choice)
    files = {
        "stations": meta | {"support": s, "coverage": c, "issues": x["start"]},
        "points": output,
        "clocks": stress(y, archive, choice),
        "exposure": warnings,
        "intervals": b,
        "timing": shifts(y, archive),
        "gates": gate,
    }
    return files


if __name__ == "__main__":
    check("chosen")
    fixed = read("choice")
    residuals = read("residuals")
    for year in YEARS:
        results = score(year, fixed, residuals)
        for key, value in results.items():
            save(f"{key}-{year}", value)
        print(
            year,
            {k: int(c["physical"]) for k, c in results["stations"]["coverage"].items()},
        )
