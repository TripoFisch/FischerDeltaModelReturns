# Independent Sacramento routing results

The two independent winter pulses give a mixed answer. Lower-river absolute storage reduces native Freeport RMSE from 94.06 to 69.06 m³/s in January and 66.84 to 65.39 m³/s in February against the old zero-transit anchored baseline. But the stronger old central **absolute** control already achieves 71.13 and 65.64 m³/s. Most of the apparent gain is removal of a pre-origin constant offset; the incremental storage/routing gain is small. January crest timing improves, February timing worsens, and seasonal controls often need the offset. **Do not promote one routing or anchoring rule everywhere from these results.**

These are observed-boundary conditional hindcasts, not issued 14-day forecasts. They are independent of the earlier April/November river comparisons; we cannot guarantee that every date was unseen during all historical development. No candidate coefficient was fitted to the six scored windows. The [methods and frozen selection rules](README.md), two plan files and all accepted/rejected daily origins retain that distinction.

## What was actually run

Six 14-day windows, three targets, eight fixed alternatives and two score filters produced 288 complete score records. The calendar controls begin May 15, July 25 and September 15, 2026. The winter pulses begin January 4 and February 21; the March 1 control overlaps February and is **not a third independent pulse**. Both winter pulse windows have complete primary native and filtered prediction support. Seven focused tests passed. The serial compute job used 3.021 CPU seconds and 147.6 MiB peak memory.

The primary local route takes observed Verona and American River flows. The secondary full route takes Wilkins, Feather, Bear and American flows, with no post-origin Verona target injected. The latter is not independently selected for upper-reach timing: Verona's waveform selected the dates for the primary experiment. Dates are fixed before model scores; geometry and offsets are fixed before each score calculation.

Each cell below is evaluated on the same finite support as every other alternative for that target/window/filter. Across different targets and filters the support differs, sometimes severely. A 14-day window is 336 h; a complete 15-minute knot sequence spans 335.75 h and a complete hourly sequence 335 h. These endpoint intervals are not a missing-data penalty.

| Window start | Selection | Local native hours | Local Godin hours | Through Verona Godin hours | Through Freeport Godin hours |
| --- | --- | ---: | ---: | ---: | ---: |
| 2026-05-15 | Control | 335.75 | 327 | 71 | 91 |
| 2026-07-25 | Control | 335.75 | 335 | 335 | 335 |
| 2026-09-15 | Control | 103.50 | 41 | 67 | 122 |
| 2026-01-04 | Pulse | 335.75 | 335 | 78 | 52 |
| 2026-02-21 | Pulse | 335.75 | 335 | 175 | 151 |
| 2026-03-01 | Control | 335.75 | 335 | 71 | 44 |

The September local comparison covers only 103.5 native and 41 filtered hours after source gaps and the declared storage warmup. It must not be read as a complete 14-day success. Through-route winter timing is censored because retained common support is gapped/too short: January through-Freeport has only 52 filtered hours. This is a boundary-data and initialization-support failure, not evidence that no flood wave propagated. The benchmark keeps those gaps explicit rather than filling them or relaxing its rule.

## Lower-river pulse interpretation

| Diagnostic | January 4 pulse | February 21 pulse |
| --- | ---: | ---: |
| Observed apparent Verona→Freeport crest lag | 7 h | 8 h |
| Old / new Verona routing time scale | 9.76 /5.42 h | 10.26 /5.84 h |
| Old central / new storage crest error | +4 /−1 h | −1 /−5 h |
| Old central absolute / new storage absolute recession error | +1.86 /−2.12 h | −4.39 /−8.65 h |
| Native RMSE: old central absolute / new storage absolute | 71.13 /69.06 m³/s | 65.64 /65.39 m³/s |
| Filtered RMSE: old central absolute / new storage absolute | 65.74 /65.30 m³/s | 64.07 /63.55 m³/s |
| Filtered RMSE: new translation absolute / new storage absolute | 65.72 /65.30 m³/s | 63.92 /63.55 m³/s |
| Local pre-origin offset | +42.31 m³/s | +105.85 m³/s |
| Filtered signed volume error: old zero / new storage absolute | +88.86 /+35.78 million m³ | +67.36 /−57.85 million m³ |

Positive timing error means late; positive volume error means too much predicted water. The February bias changes sign when the offset is removed; this is not closure of the observed water budget. Offsets are previous 72-hour target-minus-input means, not a measured drain, abstraction or storage release. In summer, local filtered storage RMSE is 9.70 m³/s with the offset and 23.08 without it. The March overlapping control also regresses against the old absolute route: native 66.74→79.17 m³/s. Neither always keeping nor always dropping the offset is justified.

Within a fixed new geometry/time-scale hypothesis, replacing translation with coupled storage improves the two pulse native RMSEs by only 0.55 and 0.52 m³/s, and filtered RMSEs by 0.42 and 0.37 m³/s. This is measurable in these frozen calculations, but two pulses and provisional/revised gauge data do not establish statistical or operational superiority. There is no parameter tuning or significance claim.

Filtered crest lags are apparent **flood-wave** timing. American River inflow, lateral exchange and tides can change peak identity. They do not validate parcel transit, longitudinal dispersion, spill arrival, or a full contaminant hydrograph. The centered Godin filter uses 35 h of future support; its timing is retrospective. The daily upstream selector classified March as a boundary-peak control; hourly filtering identifies an interior crest there, but that does not upgrade it to a newly selected independent pulse.

## Full RMSE comparison

All values are m³/s. `Anchored` adds the same pre-origin diagnostic offset; `absolute` omits it. `Old zero` is the previous rule without tributary gauge-to-mouth lag. `Old central` retains the stronger central-transit comparison. The [compact receipt](results_summary.json) retains all 288 unrounded records, including MAE, bias, NSE, peak/recession eligibility and errors, signed/excess volumes, common masks and source hashes. No average is pooled across unequal support or overlapping windows.

### Primary Verona→Freeport: native 15-minute

| Alternative | May 15 | Jul 25 | Sep 15 | Jan 4 | Feb 21 | Mar 1 (overlap) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Persistence | 161.77 | 67.03 | 76.93 | 353.59 | 278.12 | 416.96 |
| Old zero, anchored | 116.74 | 53.19 | 58.93 | 94.06 | 66.84 | 91.61 |
| Old central, anchored | 116.83 | 53.05 | 59.18 | 98.56 | 72.63 | 91.87 |
| Old central, absolute | 118.55 | 56.54 | 61.90 | 71.13 | 65.64 | 66.74 |
| New translation, anchored | 117.32 | 53.61 | 57.54 | 96.01 | 73.92 | 105.28 |
| New translation, absolute | 118.96 | 57.57 | 60.21 | 69.61 | 65.92 | 79.28 |
| New storage, anchored | 117.09 | 53.34 | 58.19 | 95.48 | 73.19 | 105.22 |
| New storage, absolute | 118.75 | 57.32 | 60.84 | 69.06 | 65.39 | 79.17 |

### Primary Verona→Freeport: retrospective Godin

| Alternative | May 15 | Jul 25 | Sep 15 | Jan 4 | Feb 21 | Mar 1 (overlap) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Persistence | 112.90 | 41.35 | 55.35 | 349.20 | 273.36 | 413.13 |
| Old zero, anchored | 19.56 | 10.23 | 6.71 | 91.05 | 65.22 | 90.30 |
| Old central, anchored | 21.94 | 10.81 | 6.69 | 94.52 | 70.78 | 90.31 |
| Old central, absolute | 29.98 | 22.31 | 21.66 | 65.74 | 64.07 | 64.52 |
| New translation, anchored | 16.44 | 9.65 | 6.82 | 92.88 | 71.55 | 103.67 |
| New translation, absolute | 25.81 | 23.14 | 21.77 | 65.72 | 63.92 | 77.26 |
| New storage, anchored | 16.53 | 9.70 | 6.83 | 92.44 | 71.09 | 103.72 |
| New storage, absolute | 25.93 | 23.08 | 21.78 | 65.30 | 63.55 | 77.25 |

### Secondary Wilkins→Verona: native 15-minute

| Alternative | May 15 | Jul 25 | Sep 15 | Jan 4 | Feb 21 | Mar 1 (overlap) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Persistence | 52.40 | 21.68 | 34.03 | 398.05 | 307.06 | 513.26 |
| Old zero, anchored | 28.02 | 8.55 | 40.35 | 186.96 | 151.11 | 162.21 |
| Old central, anchored | 28.33 | 8.63 | 39.77 | 173.52 | 145.28 | 159.02 |
| Old central, absolute | 13.01 | 18.98 | 44.50 | 365.71 | 254.61 | 236.87 |
| New translation, anchored | 28.22 | 8.73 | 39.85 | 172.88 | 143.35 | 157.70 |
| New translation, absolute | 13.17 | 19.08 | 44.34 | 365.29 | 253.45 | 235.28 |
| New storage, anchored | 28.66 | 8.74 | 39.97 | 172.63 | 142.85 | 158.14 |
| New storage, absolute | 12.89 | 19.09 | 44.24 | 365.92 | 253.40 | 235.65 |

### Secondary Wilkins→Verona: retrospective Godin

| Alternative | May 15 | Jul 25 | Sep 15 | Jan 4 | Feb 21 | Mar 1 (overlap) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Persistence | 39.44 | 21.49 | 40.15 | 455.36 | 262.26 | 710.92 |
| Old zero, anchored | 14.75 | 8.28 | 52.06 | 137.06 | 103.82 | 96.03 |
| Old central, anchored | 18.71 | 8.40 | 52.01 | 146.31 | 96.34 | 95.08 |
| Old central, absolute | 5.18 | 18.90 | 25.96 | 338.35 | 202.16 | 143.18 |
| New translation, anchored | 18.64 | 8.50 | 52.00 | 145.87 | 94.28 | 94.72 |
| New translation, absolute | 5.36 | 19.00 | 25.96 | 338.48 | 201.54 | 142.16 |
| New storage, anchored | 20.08 | 8.52 | 52.18 | 146.15 | 95.78 | 95.56 |
| New storage, absolute | 4.17 | 18.96 | 25.78 | 339.21 | 202.58 | 142.72 |

### Secondary Wilkins→Freeport: native 15-minute

| Alternative | May 15 | Jul 25 | Sep 15 | Jan 4 | Feb 21 | Mar 1 (overlap) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Persistence | 134.05 | 67.03 | 75.50 | 474.96 | 280.96 | 483.01 |
| Old zero, anchored | 123.38 | 55.17 | 73.11 | 211.43 | 113.05 | 222.39 |
| Old central, anchored | 124.93 | 54.92 | 73.61 | 230.17 | 109.61 | 215.68 |
| Old central, absolute | 121.44 | 52.40 | 67.39 | 320.44 | 289.95 | 282.23 |
| New translation, anchored | 124.30 | 55.35 | 73.21 | 224.22 | 119.31 | 223.52 |
| New translation, absolute | 121.05 | 53.04 | 67.13 | 335.91 | 289.77 | 290.36 |
| New storage, anchored | 124.31 | 55.24 | 73.28 | 219.89 | 114.38 | 223.81 |
| New storage, absolute | 120.93 | 52.93 | 67.10 | 335.76 | 288.64 | 290.60 |

### Secondary Wilkins→Freeport: retrospective Godin

| Alternative | May 15 | Jul 25 | Sep 15 | Jan 4 | Feb 21 | Mar 1 (overlap) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Persistence | 56.38 | 41.35 | 44.46 | 492.96 | 247.16 | 658.17 |
| Old zero, anchored | 32.19 | 17.15 | 39.92 | 110.36 | 88.23 | 144.44 |
| Old central, anchored | 37.49 | 17.80 | 40.68 | 160.15 | 84.00 | 138.35 |
| Old central, absolute | 24.55 | 6.46 | 30.79 | 291.21 | 252.78 | 200.16 |
| New translation, anchored | 33.92 | 17.05 | 40.30 | 138.76 | 96.60 | 143.07 |
| New translation, absolute | 20.96 | 6.66 | 31.45 | 313.65 | 250.66 | 205.25 |
| New storage, anchored | 35.72 | 17.15 | 40.31 | 138.59 | 94.62 | 144.41 |
| New storage, absolute | 22.72 | 6.58 | 31.35 | 313.85 | 249.61 | 206.22 |

The primary May and July filtered comparisons favor the new anchored alternatives, while native errors are essentially unchanged or slightly worse; tidal/intraday error remains substantial. In the through routes, offsets can compensate for large unknown fluxes and dominate rankings. January through-Verona absolute filtered bias is about−311 m³/s; an anchor reduces it, but cannot identify its physical origin. January through-Verona and through-Freeport pre-origin offsets are 365 and 408 m³/s, far larger than the local 42 m³/s. Routing alone cannot resolve this topology/boundary-budget problem. Low-variance control subsets can have very negative NSE despite small absolute RMSE; the complete metrics and support are retained rather than selecting one flattering score.

## Conservation, geometry and source audit

All 18 storage-chain receipts pass input-minus-output-minus-storage arithmetic. The largest per-stage interval residual is 6.71×10⁻⁹m³, the largest exterior interval residual 1.07×10⁻⁸m³ and the largest accumulated stage residual 1.84×10⁻⁵m³. These are floating-point integration residuals over all valid integrated intervals, including history, filter padding and restarted blocks. They do **not** assert that real river withdrawals, floodplain storage, bypasses and returns have been observed or closed. Anchored outputs are diagnostic bias-adjusted series and do not inherit the absolute chain's physical ledger.

Calendar cases reuse the frozen pre-April section fits. Winter refits both legacy and new mainstem laws using measurements strictly before January 1, 2026, and applies that cutoff to recent tributary fits. The old 1987–1998 Gridley proxy and November 2026 line geography remain explicit limitations. Winter Freeport area-flow fit R² is only 0.547 (calendar 0.521), versus about 0.97–0.98 upstream; a single flow-dependent section law is a weak closure for a tidal/backwater reach. This is a diagnostic fit statistic, not independent hydraulic validation. Upper-route extrapolation flags remain in the receipt.

Raw USGS/CDEC quality flags, approval status, invalid rows, sampling intervals and maxima are retained. Estimated/invalid samples were rejected according to the unchanged source parser; signed negative Freeport discharge was preserved. Many values are provisional and all downloads are retrospective. An independent coordinator audit verified 42 raw files and recomputed all 288 score rows, support masks and volumes from saved trajectories, using a separately implemented succession of moving means for Godin filtering. No mismatch was found. All 36 pre-origin means passed their declared gate; separating primary local availability from upper-only parameter availability remains a harness hardening task for future missing-source cohorts.

## What to improve next

The subsequent [Wilkins-selected upper-river search](UPPER_SELECTION.md) examined
228 daily origins while excluding every previously scored window. None passed
the frozen continuous-source and closed-pulse criteria. It scored no new model
prediction; the upper timing limitation remains explicit rather than being
reclassified as a successful validation.

1. Resolve observed upper-route source topology and the unmeasured time-varying water balance before trying to repair it with routing coefficients. Keep measured inflow, diversions/returns, storage change and unexplained residual separate; do not turn target residual into an input.
2. Acquire continuous quality-controlled Feather/Bear/Wilkins histories around additional pulses, including enough pre-event warmup. Select those upper-reach tests using Wilkins/input metadata rather than Verona target shape. Do not relax the gap rule after seeing scores.
3. Test physically bounded stage/backwater-dependent lower-river storage and travel scales against independent stage/discharge evidence. January wants less delay than the old rule; February rejects the new uniformly shorter delay. Keep both controls, explicit geometry dates and independently chosen episodes.
4. Continue full spill-curve validation separately: water-particle speed, lateral exchange and longitudinal dispersion require tracer/hydrograph evidence beyond these flood-wave crests. A successful river boundary must pass its entire water and constituent history into the Delta.
5. Only after boundary and state tests, rerun an as-issued contest with forecast upstream operations/weather, lead-specific errors and coherent ensembles. These observed-input 14-day windows diagnose the engine; they do not demonstrate 14-day forecast skill.

## Receipts

Canonical compute archive: `/srv/fdmr-compute/research/river-salinity-20261204b/`, directories `independent-results`, `independent-winter-results`, both selections and `observations/independent*`. Local archive: `outputs/river-salinity-increment/independent-results.tar.gz` (workspace relative). SHA 256: `23e07124902aaebd9c2582212144f72753c2f77025067308dbf67d18e64c9671`.

| Cohort | Selection SHA 256 | Result SHA 256 |
| --- | --- | --- |
| calendar | `96dc9532a554a29f9aef5a1cef5b7b7cbd678b5bd3ff7b08f665ccd1b00f1dbf` | `386d1342746e643aa34029eab8490d03383b88732870aedb21ccfaf8a7a59fd1` |
| winter | `fa5e4a6654b008bc50a4e147d1eda6201c3106e33987b06a5e51cf3a83e1d17c` | `3e4f402159da83239bc4c9204c355b607db80ea857f0f535ff6ee5d492815437` |

The compact receipt also hashes both declarations, complete trajectories, plans and independent arithmetic audit; it embeds source closure, geometry/parameter receipts, all score records and all 18 numerical budgets. [USGS tidal-filter documentation](https://water.usgs.gov/usgs/osw/adaps/tidal_filter.html) and the [USGS flood-wave versus water-particle discussion](https://pubs.usgs.gov/fs/FS-168-97/) explain the distinction behind the timing diagnostics.
