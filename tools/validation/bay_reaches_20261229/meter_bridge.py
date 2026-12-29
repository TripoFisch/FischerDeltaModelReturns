"""Stress the meter bridge without using any future sensor data."""

from meter_ec import (
    BANDS as BANDS,
    BASE,
    CASES,
    N,
    SCR,
    TR,
    basis,
    csv_rows as csv_rows,
    design,
    digest,
    forecast,
    get_sites,
    json,
    np,
    package,
    read,
    save,
    sqlite3,
    timeseries,
)
from meter_check import checks
from region_review import assembly as assembly
from warm import driver

TIMING = "zerofade pairweek pairtwo tidefast levelfast oneday fortnightfade".split()
OPENING = "firstfix cyclefix logfix".split()
LIMIT = "byday bywave qualify".split()
STRESS = ["plain", "delay1", "delay6", "delay24", "cbelow", "cabove", "nodata"]
TRACK = ["relax", "halfshift", "shift", "anchored"]
BANK = [*TIMING, *OPENING, *LIMIT]


def smooth(s):
    return np.convolve(s, np.ones(100), "same") / np.convolve(
        np.ones_like(s), np.ones(100), "same"
    )


def bridge(y, h, base, k=0):
    f, rec, last = forecast(y, h, base, k)
    # If no timely reading exists, keep the reference fallback.
    use = {a: f[a] for a in TRACK}
    if rec["status"] != "meter":
        return (
            {**use, **{a: base if a == "zerofade" else f["relax"] for a in BANK}},
            last,
            rec,
        )
    level = f["recent"][0]
    # Recover the raw harmonic term, before nonnegative clipping.
    t = (np.arange(1 - len(y), 1) - k) / 4
    b = basis(y, t, 21)
    wave = design(h, BASE) @ b[0] if b else np.zeros_like(h)
    low = smooth(base)
    delta = wave - (base - low)
    offset = level - base[:96].mean()
    fa = lambda days: np.exp(-h / (days * 24))
    for tag, df, dw in [
        ("pairweek", 7, 7),
        ("pairtwo", 2, 2),
        ("tidefast", 7, 2),
        ("levelfast", 2, 7),
        ("oneday", 1, 1),
        ("fortnightfade", 14, 14),
    ]:
        use[tag] = base + fa(df) * offset + fa(dw) * delta
    use["zerofade"] = base
    use["firstfix"] = base + fa(7) * (level + wave[0] - base[0] + delta - delta[0])
    use["cyclefix"] = base + fa(7) * (level - base[:100].mean() + delta)
    ratio = np.clip(np.log1p(level) - np.log1p(base[:96].mean()), -np.log(2), np.log(2))
    use["logfix"] = base + fa(7) * ((np.exp(ratio) - 1) * (low + 1) + delta)
    # Restrict the background correction by elapsed daily variability.
    m = y[-21 * N :].reshape(21, N)
    valid = np.isfinite(m).reshape(21, 24, 4).any(axis=2).sum(1) >= 20
    paired = valid[1:] & valid[:-1]
    daily = np.nansum(m, 1) / np.maximum(np.isfinite(m).sum(1), 1)
    rms = np.mean(np.diff(daily)[paired] ** 2) ** 0.5 if paired.sum() >= 7 else 0.0
    amplitude = np.std(base - low) * np.sqrt(2.0)
    use["byday"] = base + fa(7) * (np.clip(offset, -rms, rms) + delta)
    use["bywave"] = base + fa(7) * (np.clip(offset, -amplitude, amplitude) + delta)
    # Compare to the two previous tidal-day phases with the same offset tolerance.
    steps = np.array([99, 199])
    phases = np.arange(-2, 3)[None, :] - 1 - steps[:, None]
    z = y[phases]
    good = np.isfinite(z).sum(1)
    observed = np.nansum(z, axis=1) / np.maximum(good, 1)
    discrepancy = 0.0
    if np.all(good > 0):
        prior = design(t[-1 - steps], BASE) @ b[0] if b else np.zeros(2)
        discrepancy = float(np.sqrt(np.mean((observed - prior - level) ** 2)))
    weight = rms / max(rms + discrepancy, 1e-8) if np.all(good > 0) else 0.0
    use["qualify"] = base + fa(7) * (weight * offset + min(rec["skill"]) * delta)
    rec.update(day=rms, amplitude=amplitude, last_shift=discrepancy, trust=weight)
    rec["clipped"] = {key: int((x < 0).sum()) for key, x in use.items() if x.min() < 0}
    use = {key: np.maximum(x, 0) for key, x in use.items()}
    np.testing.assert_allclose(use["pairweek"], f["relax"], atol=1e-9)
    np.testing.assert_array_equal(use["zerofade"], base)
    return use, last, rec


def assemble():
    receipts = {}
    for c in CASES:
        issue = json.loads((TR / (c + "-control.json")).read_text())["issue"]
        loc = get_sites(c)
        with read(c, "prior") as p:
            t, base = p["t"], p["y"]
        h = (t - issue) / 3600
        conn = sqlite3.connect(
            (package(c) / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1", uri=True
        )
        reader = driver.Readings(conn)
        rec = receipts[c] = {}
        for flag in STRESS:
            lag = 4 * int(flag[5:]) if flag.startswith("delay") else 0
            data = {}
            holds = []
            proof = {}
            for j, r in enumerate(loc):
                y = timeseries(reader, r["site"], issue, lag)
                if flag == "nodata" and np.isfinite(y).any():
                    y[np.flatnonzero(np.isfinite(y))[-1]] = np.nan
                if flag in ("cabove", "cbelow"):
                    y *= 1.03 if flag == "cabove" else 0.97
                out, held, checks = bridge(y, h, base[:, j], lag)
                proof[r["site"]] = checks
                holds.append(held)
                for a, v in out.items():
                    if flag != "plain" and a not in TRACK + LIMIT:
                        continue
                    for mode in ("all", "guard"):
                        key = flag + "_" + mode + "_" + a
                        if mode == "guard" and 2 <= j < 10:
                            v = base[:, j]
                        if key not in data:
                            data[key] = base.copy().astype(float)
                        data[key][:, j] = v
            rec[flag] = dict(history=proof, last_at=issue - lag * 900, predicted={})
            np.savez(SCR / (c + "-" + flag + "-shifted.npz"), hold=holds, t=t)
            for key, z in data.items():
                assert np.isfinite(z).all()
                if key.startswith("plain_all_") and key.split("_")[-1] in TRACK:
                    with read(c, key.split("_")[-1]) as p:
                        np.testing.assert_array_equal(z, p["y"])
                name = "gauge" + key
                rec[flag]["predicted"][name] = digest(z)
                np.savez_compressed(SCR / (c + "-" + name + ".npz"), t=t, y=z)
        conn.close()
        print(c, "verified", len(rec))
    for flag in STRESS:
        save(
            "meter-bridge-" + flag + ".json", {c: v[flag] for c, v in receipts.items()}
        )


if __name__ == "__main__":
    checks()
    assemble()
