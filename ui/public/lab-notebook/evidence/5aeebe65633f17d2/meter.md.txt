# Predicting a meter and forecasting a river

A conductivity meter sits at one point. Its tide can differ from the cross-section average. This study estimates the reading someone might actually see. The estimate never changes a model water balance, salt flux, channel geometry, external forcing or particle. It cannot establish that a simulation of salt everywhere has improved.

Use the original snapshots and historical controls from [the replay guide](directions.md). Reconstruct station identity and exact issue timestamps with [the clock checks](verification.md). Start with the same ordinary Python environment. Do not overwrite an unrelated trial. The calculations of local histories use exact quarter hours up to and including the issue. They do not consult future observations. The model-assisted variants start from the original full hydraulic reconstructions, with their later forcing limitations.

```sh
python -B meter_ec.py
for group in meter waves carry weights curves
do
  arms=$(python -B -c "from meter_ec import GROUPS;print(' '.join(GROUPS['$group']))")
  python -B region_review.py "ec$group" fixed $arms
done
python -B meter_check.py
```

The control uses the last reading no older than six hours. If a gauge does not have such a reading, these point trials revert to the original solver. With fewer than 20 occupied hours in the past 25, they revert to the last available reading. The receipt lists fallback cases and hashes. Filtered harmonics require 80% hourly occupancy and at least 20 occupied hours in each 25-hour local running mean. The estimate falls back to a zero tidal term when unsupported. The phase-only controls pool readings within about half an hour along a repeating 24 h 50 min clock. The harmonic residual model uses a real UTC clock and a prelaunch 25-hour filter, excluding both unsupported end portions. For coherence, an older fit forecasts a distinct earlier period and a second variant requires agreement in two such tests.

The local model background is the forecast's centered 25-hour running mean minus the mean of the first 24 forecast hours. This uses the forecast trajectory, never the verifying measurements. The half-strength rule uses half this change and the full local meter tide. The relaxation rule starts from the full change and local tide and fades toward the raw model with an e-folding time of seven days. Negative concentrations are clipped at zero. The nonlinear rules work in transformed units with an optional correction of the generated mean. They serve as point scenarios only.

Each primary result is derived on 233 station and issue combinations, with 231 held readings. Per-band masks can differ. All station histories are available to the point estimator when present, **including** the eight excluded from the hydraulic analysis. These sites have therefore lost their independent status for this test. The separate tables marked `preserve` restore the untouched solver at all eight. The `excluded` block refers to original membership even when those sites are now assisted. The 17 extra restored November sites are an outlying-station veto. They do not change the initial analysis. The paired comparison uses common observed records, but this additional station information was never promised for DSM2. Check both observed-unit errors and relative changes, alongside local regressions and wins over the unchanged last reading.
