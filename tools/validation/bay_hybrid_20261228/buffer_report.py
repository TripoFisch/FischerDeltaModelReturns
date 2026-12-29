"""Check saved data and print the day-five-anchor tests."""

import numpy as np
from buffer_trial import HERE, read, KEYS, events


def report():
    rows = read("buffer-results.json")
    out = [
        "# Does extra thermal delay help throughout the season?",
        "",
        "On the 426 summer and autumn starts, the extra delay improved on three-day smoothing in both areas in 2024. Smoothing had lower mean error in both areas in the other two years. We kept the current settings.",
        "",
        "Each value is the RMSE of daily water temperature in °C at paired hours. **Short** uses air through day five. **Smooth** averages three days of air departures beyond day five. **Memory** starts with the day-five departure and blends in later days using each station's thermal retention. **Fixed** carries the day-five departure unchanged. **Fade** allows that single departure to decay. **Buffer** uses memory with a three-day starting value.",
        "",
        "Year | Area | Days ahead | Pairs | " + " | ".join(KEYS),
        "---|---|---|---:|" + "|".join(["---:"] * 7),
    ]
    for y, areas in rows.items():
        with np.load(HERE / f"buffer-{y}.npz") as f:
            assert f["methods"].tolist() == list(KEYS)
            names = f["names"].tolist()
            for area, data in areas.items():
                ix = [names.index(s) for s in data["variants"]["memory"]["sites"]]
                assert events(f["daily"][:, ix]) == data["indicators"]
                z = f["scores"][:, ix]
                for lead, i in (("whole", 0), ("week2", 7), ("day14", 13)):
                    v = z[:, :, i:]
                    w = v[np.isfinite(v[..., 0])]
                    rms = np.sqrt(np.mean(w * w, axis=0))
                    for val, m in zip(rms, KEYS, strict=True):
                        src = data["variants"].get(m, data["variants"]["memory"])[
                            "scores"
                        ][lead][m]
                        assert len(w) == src["n"] and abs(val - src["rmse"]) < 1e-9
                    out.append(
                        f"{y} | {area} | {('All', '8–14', '14')[(0, 7, 13).index(i)]} | {len(w):,} | "
                        + " | ".join(f"{x:.4f}" for x in rms)
                    )
    out += [
        "",
        "The three alternatives never beat Memory in mean error in any year and area. Its worst day-fourteen reversal against Short was in 2026 rivers. The 752 paired days gave errors of 1.1615°C with Memory, 1.1505°C with Short and 1.1428°C with Smooth.",
        "",
        "## Temperature excursions",
        "",
        "The table sums forecast days across two sturgeon temperature ranges, three years and two areas. One water day can contribute to both ranges and to multiple starts. A protected comparison requires no additional missed or false excursions against Seasonal, Short and Smooth in that area, year and temperature range.",
        "",
        "Method | Missed | False | Protected out of 12",
        "---|---:|---:|---:",
    ]
    pairs = [
        d
        for s in rows.values()
        for g in s.values()
        for label, d in g["indicators"].items()
        if label.endswith("-0")
    ]
    for m in ("seasonal", "short", "smooth", "memory", "buffer"):
        n = sum(
            all(d[m][k] <= d[ref][k] for k in ("missed", "false") for ref in KEYS[:3])
            for d in pairs
        )
        out.append(
            f"{m} | {sum(d[m]['missed'] for d in pairs):,} | {sum(d[m]['false'] for d in pairs):,} | {n if m in KEYS[3:] else '-'}"
        )
    out += [
        "",
        "All twelve comparisons had measured excursions. Both delays reduced aggregate false alarms relative to Smooth while increasing misses. The [complete results](buffer-results.json) include the half-degree sensitivity and all site checks. See also [earlier springs](may.md) and [daily seasonal performance](long-weather.md).",
    ]
    (HERE / "buffer.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    report()
