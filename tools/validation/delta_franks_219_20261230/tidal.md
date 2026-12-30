# Why the simulated stage changes the answer

[The zero-metre check](README.md) had allowed only 14 to 17% of the original exchange. The two end levels actually range from 0.87 to 2.48 m above NAVD88 in these three simulations. In shallow water a metre of additional depth changes resistance dramatically. For example, at a 100 m lateral limit, C rises from 53.11 at zero to 277.58 at 1.5 m and 500.66 at 2.5 m. Between A and D the consumed head share falls from 36.1% to 24.4% at 1.5 m.

## Separate the effects

Recompute pressure solutions at half-metre stage increments from zero through 2.5 m, constrained to mapped water. Use the mean of the two end levels for the common surface. Interpolate the unit discharge, storage and velocity properties in stage without extrapolation. Compare a footprint fixed at its initial zero-level extent. A newly connected patch enters the stored volume as the trial surface rises. Interpolation spreads that change over a half-metre stage band. These are static footprints without an explicit inundation or drainage clock.

For each connecting face take both 5 m half-cell distances L and corresponding flow areas B equal to 10 m times local depth. Let f denote its face flow divided by total unit-pressure flow. Summing L f² / (g B) gives an effective inertia M. This assumes a single velocity pattern scales through a reversal. Use the previous discharge and solve

```text
M (Q - Q_old) / 300 + Q |Q| / C² = level at 216 minus level at 219
```

Initialize with the issue-time equilibrium gradient. The first case omits inertia. The second includes it but leaves out changes in stored water. In the next two cases let S be the volume change divided by 300 seconds. The discharges toward 219 are Q + w S at the entrance and Q − (1 − w) S at the exit. Use equal shares or the mean unit pressure over the wet area for w. This is a diagnostic reduction of a two-dimensional solution. The spatial current pattern is not recomputed dynamically.

| Case | Gross at 216 | Gross at 219 | Worst direction agreement |
|---|---:|---:|---:|
| 100 m friction only | 89.7–92.0% | 79.5–81.9% | 92.9% |
| 100 m with inertia | 85.0–87.0% | 75.3–77.4% | 98.9% |
| 100 m equal storage split | 74.7–77.2% | 84.7–86.4% | 98.8% |
| 100 m pressure split | 79.4–81.5% | 89.2–90.7% | 98.1% |
| 100 m pressure split, fixed banks | 70.5–71.8% | 77.6–78.4% | 98.2% |
| 40 m pressure split | 71.9–73.4% | 75.1–76.2% | 99.1% |
| 200 m pressure split | 82.3–84.9% | 110.4–111.5% | 95.3% |

At 100 m the pressure split narrowly misses the 80% floor twice. Both the 200 m friction and 200 m pressure variants pass the original sign and gross flow gates. Friction alone omits storage, and the latter stores 2.51–2.53 times the original volume. Do not transfer either result. All [response checks](response.json) close to within 4e-17 of absolute transported volume. Storage metrics are placeholders of zero for no-storage cases. See the [reservoir study](reservoir.md) and [replication](README.md).
