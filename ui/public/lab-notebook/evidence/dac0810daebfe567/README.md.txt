# Forecasting a tide, its opposing currents and the salt between them

A new way of timing the tide improved every well-sampled current forecast in this development replay. At a fixed point on the river, the lower and upper currents can briefly move in opposite directions. Their average can be close to zero. Even the improved forecast **missed 177 of 227** measured instances of opposed motion. The new method is a candidate for an independent test.

We used Stumpner and Violette's [USGS velocity profiles](https://doi.org/10.5066/P14QSDXY) and [USGS conductivity pairs](../bay_bed_density_20261229/inputs.json). Each forecast began at 00 UTC on 15 August 2021, 15 January 2022 or 15 August 2022. The model had the previous fourteen days to estimate its local response. No later measured flow, pressure or conductivity enters the forecasts. These are historical experiments on previously studied seasons. Archived instruments and revised values may have been unavailable at launch. No issued competing model was matched here.

## What changed

The seven-component tide tries to learn closely spaced frequencies from two weeks. The alternative computes the changing positions of the Sun and Moon throughout the month. Local readings set the response of each tidal band. A second step models the delay of shallow tidal products and the effect of drag on shape. To estimate the speed difference between depths, look up the most similar earlier tidal phase on each of four different days. A final correction moves the background flow only when the closing 25 hours and the fitted fortnight trend agree in direction. The signed conductivity difference uses the same agreement check on its own residuals.

| Mean of station-issue RMS errors | Last value | Previous mean | Seven components | Astronomy with products | Local drag and delay | Combined |
|---|---:|---:|---:|---:|---:|---:|
| Both current halves, cm/s, six issues | 86.21 | 53.75 | 20.84 | 13.35 | 11.94 | **11.60** |
| Current days 1–5 | 86.64 | 54.12 | 17.42 | 12.49 | 11.63 | **11.68** |
| Current days 8–14 | 86.45 | 53.59 | 21.50 | 13.48 | 11.95 | **11.31** |
| Lower minus upper conductance, µS/cm, four issues | 2,196 | 1,701 | 1,608 | 1,437 | 1,428 | **1,219** |
| Bay Point alone, µS/cm, three issues | 2,284 | 1,840 | 1,813 | 1,572 | 1,562 | **1,322** |

The columns correspond to `hold`, `mean`, `lunar`, `compound`, `local_stress`, and the [hybrid](hybrid.json) `both` current and `shift` conductivity. RMS first averages squared errors on the identical valid observations of each issue, then takes the square root. Each issue has equal weight in this table. Individual lead days and explicit gaps are in each report. A win means lower RMS on the same target. Shared dates and weather limit the independent sample count.

| Station and launch | Seven-band current → combined, cm/s | Seven-band conductance difference → combined, µS/cm |
|---|---:|---:|
| Bay Point, Aug 2021 | 21.19 → 11.84 | 1,282 → 1,169 |
| Bay Point, Jan 2022 | 29.19 → 13.74 | 2,900 → 1,649 |
| Bay Point, Aug 2022 | 24.30 → 15.57 | 1,255 → 1,149 |
| Van Sickle, Aug 2021 | Missing profiles | Upper sensor unverified |
| Van Sickle, Jan 2022 | 17.28 → 9.88 | Upper sensor unverified |
| Van Sickle, Aug 2022 | 17.46 → 11.88 | Upper sensor unverified |
| Toland, Aug 2021 | Incomplete training | 995 → 907 |
| Toland, Jan 2022 | 15.62 → 6.71 | Stale training data |
| Toland, Aug 2022 | Missing profiles | No paired trial |

## Limits that matter

- [Availability and pressure](cutoff.json) show a minimum of 80% valid target-specific rows in **each** fortnight for grouped scores. Toland has only 320 prior current pairs in August 2021. Its conductivity record qualifies individually but any method depending on this short current history is fragile. In January only 206 earlier differences are valid and the last is nearly twelve days old. The current still qualifies. The stricter all-input comparison is Bay Point alone.
- Velocity means the equal-weight average of usable acoustic bins in each half of the sampled column. Acoustic range is relative to the transducer. We use it as an approximate height above bed. Surface and bed gaps and channel width preclude a channel discharge claim. Bay Point has conductance probes 4 and 30 ft above bed. Toland has an unknown upper height and many reversed differences. Conductivity indicates salt and the forecast concerns the **difference** between readings. Point locations and times do not establish identical water parcels. No inference of density inversion or conserved mass follows from a negative reading.
- A turn is confirmed on both sides and compared on valid rows using unique events within 90 minutes. With both halves counted there were 324 turns in each direction. The combined method matched 323 into flood and 315 into ebb, versus 282 and 306 for the seven-band tide. On their common 282 and 306 turns, flood mean absolute timing error fell from 27.82 to 15.16 minutes, ebb from 23.07 to 21.07. The sampling interval is 15 minutes. Small improvements need replication. Ebb worsened at Bay Point in August 2021 and Toland in January 2022.
- Require simultaneous speeds of at least 2 cm/s in opposite directions and the correct sign at each depth. Hits increased from 25 to 50 of 227 measured quarter hours and false alarms fell from 126 to 59. The remaining misses rule out a reliable prediction of short salt exchanges. The agreement correction also worsened summer currents compared to the phase estimate without that correction.
- The [twelve-cell supply mechanism](../bay_stratification_20261229/reproduce.md) held water and scalar anomalies to the prescribed means, with limited vertical supply from the difference between neighboring lower gauges. The mean comes from an external prediction. Even with better tides this method missed local vertical salt differences. [Substituting real future drivers](drivers.json) is a separate conditional diagnostic. Giving it both future measurements still worsened both summers at Bay Point. No model or public forecast was changed.

## Follow the experiments

Read [the numerical audit](checks.txt), [input identities](inputs.json), and [replay instructions](reproduce.md). The compiled comparisons list every variant and its paired comparator. Names shared across methods with identical values appear once. The two different salt blends are distinguished in the table. A row named `hybrid` in the residual test belongs to that earlier trial.

1. [Training and verification windows](cutoff.json), [baseline forecasts](baseline.json), [future inputs as a diagnostic](drivers.json).
2. [Prelaunch residuals](residual.json), [tidal phase and travel](analog.json), [orbital forcing](sky.json), [harmonic resolution](constituents.json).
3. [Salt transport with the new tide](advection.json), [local delay and friction](distortion.json), [freshwater background](river.json), [combined forecasts](hybrid.json).

The next test should freeze the two current variants, the signed conductivity method, and the reversal thresholds before using an independent campaign. It should include real publication delays, ordinary noise and missing measurements. The method supplies point predictions. It still needs independent checks on channel transport and on how a forecast handles unseen river conditions.
