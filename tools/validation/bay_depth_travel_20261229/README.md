# Why a correction at Port Chicago should last longer than one at Collinsville

The new station estimate was closer to measured conductivity than archived DSM2 QUAL in **all 21 full fortnights**. It reduced error both inside and outside the comparison area. However, the first five days still include a loss at Collinsville and 15 regional cases grew more than 5% worse than the earlier five-day adjustment.

This is a **historical reconstruction**. The estimator reads the complete simulated fortnight and the previous week of measured conductivity. The archived hydraulic run may have used information that was unavailable at launch. These comparisons cannot establish a win over an issued competing forecast. No simulated salt, channel flow, public forecast or operating setting was changed.

## What the stations measured

All scores are root mean squared error in specific conductance at 25 °C, in µS/cm. Lower is better. Each issue and station receives equal weight after computing RMS at its own valid quarter-hour observations. A win requires strictly smaller error on those timestamps. Conductivity indicates salt but does not directly measure salt mass.

| Full 14-day comparison | Cases | Original water model | Five-day correction | Earlier ramp | New station estimate | DSM2 QUAL | Wins vs QUAL |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven matched sites | 21 | 853 | 732 | 828 | **584** | 859 | 21 |
| Five closer position matches | 15 | 608 | 575 | 585 | **520** | 616 | 15 |
| All stations with common support | 122 | 426 | 389 | 417 | **343** | N/A | N/A |
| Outside the eight flagged gauges | 98 | 314 | 296 | 309 | **274** | N/A | N/A |

The earlier ramp also beat QUAL on all 21, with larger mean error. The new estimate improved on the five-day correction in 93 of 122, the raw field in 108 and the archived last reading in 72. Holding averaged 642. On the seven matched sites holding was closer in eight of 21. At Antioch on October 3 the new error rose from 1,033 to 1,378 compared with the five-day correction. Every station remains in [the original comparison file](flushing.json). Look for `internal_head`.

The seven sites are Bacon Island, Middle River, Prisoners Point, Port Chicago, Collinsville, Antioch and Jersey Point. Port Chicago and Prisoners Point have uncertain positions and are excluded from the stricter five. The eighth flagged site, Emmaton, is outside both QUAL comparisons. Its regional result is retained. Across the 43 sites and three issues, 124 of 129 launches had at least 24 readings. Grant Line Canal East on October 3 and OH4 on November 2 lacked the comparable launch hold and forecast fit. Their hydraulic rows remain visible. Two comparison counts are therefore useful, 124 hydraulic rows and 122 with all standard controls.

| Lead | Region, five-day adjustment | Region, new | Seven sites, new | QUAL | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Days 1–5 | 320 | 293 | 571 | 861 | 20/21 |
| Days 8–14 | 430 | 375 | 599 | 856 | 21/21 |
| Day 14 only | 407 | 371 | N/A | N/A | N/A |

There is no separately matched day-14 QUAL reference here. The lone short-window loss was October 18 at Collinsville, 1,410 against 1,242. Its 14-day RMS was 1,107 against 1,142. The [numerical audit](checks.txt) lists all 21 full-period margins. The smallest was 11.65 µS/cm. Small differences need measurement scrutiny.

## The correction, step by step

The [regional generator](partition.py) uses historical issues at 08:00 UTC on October 3, October 18 and November 2, 2026. The last training sample is the launch clock. The first target is 15 minutes later, and target 1,344 is exactly 336 hours later. No target meter values enter the corrections. The reference and candidate share the earlier reconstruction clocks and sensor assignment.

1. **Restore the level at launch.** Take the mean difference between the previous 100 quarter-hour gauge samples and the simulated first 100 samples on matching cycle indices. Require at least 75 valid nonnegative earlier readings. The old correction adds this offset to the model and lets it fade exponentially with a 120-hour time constant. This comparison across adjacent 25-hour periods is an approximation to tidal phase.
2. **Correct the tide independently.** For each eligible sensor, fit daily and twice-daily responses to the previous week and separately to all 14 days of simulated conductance. The regressors come from calculated lunar and solar positions, combined at the earlier solar weight of 0.46. Both fits include a constant and linear drift. Only half the complex coefficient difference for the oscillating components is added to the future simulated curve. This changes both delay and amplitude. It never directly adds the drift coefficient. See [admittance.py](admittance.py) and [memory.py](memory.py). Eligibility requires at least 126 covered hours, a reading in the last three hours and a usable, nonconstant prior response. The earlier fit mask also required full rank.
3. **Find the local position on the salt front.** [paths.py](paths.py) splits the historical network at the 43 assigned positions. The shortest channel paths reproduce 129 published lengths to within 0.001 m. For each station seek the nearest saltier and fresher station along connected reaches. Both ends need eligible earlier records and adequate closing coverage. Require a difference in prior 25-hour mean conductance greater than 5 µS/cm and greater than 3% of the sum of both means. Search no farther than two excursions of 12.420601 hours at 0.25 m/s, about 22.36 km. These are nominal network distances. A path does not guarantee an open gate or exchange on that tide.
4. **Estimate the duration of the correction.** For each path of length L with link lengths dᵢ and depths hᵢ, take H = (L / Σ(dᵢ / √hᵢ))². Each depth is the negative interpolated bottom elevation at its segment midpoint. This is a still-water reference. When unavailable or nonpositive use the stated 5 m scenario. The reduced acceleration is g′ = 9.81 × 0.00075 × |ΔEC| / 1500. These coefficients approximate a density contrast from conductivity using the earlier layer study. An ideal two-layer internal wave with equal depths has speed √(g′H) / 2. [propagation.py](propagation.py) estimates the delay in hours as L divided by this speed and by 3,600. Because the observed contrast is horizontal, this is a **time-scale hypothesis**. It does not measure stratification or establish water residence time.
5. **Apply the local rule.** When both neighbors exist, [flushing.py](flushing.py) uses the sum of the two delays as the new exponential decay time. At Collinsville these were 19.35, 26.41 and 15.77 hours. At a saline end with just a fresher neighbor, retain a fraction r of the initial offset throughout the window and decay the remainder over 120 hours. Here r is the variance of the prior fitted astronomical signal without linear drift divided by the earlier observation variance plus the square of the larger of 5 µS/cm and 3% of the mean. Elsewhere retain 120 hours. Add the level term, clip at zero, then apply the harmonic change and clip at zero again. None of these operations transfers tracer mass into the model.

This rule keeps the original simulated tide useful at Port Chicago. Its three errors were 1,551, 1,429 and 1,370. The average was 1,450 compared with 1,475 for the constant level shift and 2,004 for the independent local estimate. The constant shift was better on October 3. Directly propagating the neighbor’s offset inland gave 375 regionally, behind the 363 obtained by correcting the tide alone. Timing the relaxation proved more useful than copying the neighbor's concentration difference.

## Stress tests and limits

On the original 122-case mask, removing six hours of prelaunch data raised regional error from 343 to 348. Removing a full day raised it to 353, with 120 fits and two fallback cases. All 21 full-period QUAL comparisons remained favorable in both scenarios. Multiplying the training readings by 0.97 or 1.03 also preserved all 21 wins. Changing only the verification readings gave regional errors of 357 and 350. No competitor comparison is claimed at that changed measurement scale.

The [sensitivity report](resilience.json) distinguishes exact last samples from the previously archived held reference. One exact sample is missing at nominal launch, Port Chicago on November 2. A full-day gap removes the exact last reading from 41 of the original 122 comparisons. Only 81 have an earlier simultaneous held comparator in that test. Such rows can still be compared with QUAL and hydraulic output on their original target times. The audit’s `complete` lines use the fixed regional mask. Its `sensitivity` lines require an exact final sample. Daily error summaries have their own counts. Clock and scale perturbations reuse the same weather and gauges.

## A separate observation-only check at depth

The USGS forecasts used only the first 14 days to predict days 15–28 UTC of August 2021, January 2022 and August 2022. These earlier dates have **no matched QUAL run** in this study. The [previous gauge study](../bay_forecast_layers_20261229/README.md) defines the measured acoustic halves, flood sign and coverage. The seven usable station launches have six lower, five upper and four signed difference records meeting 80% coverage before and after launch. Only Bay Point has all required supports at once. Van Sickle lacks a suitable upper record. One Toland current record was sparse and one lower reading stale. The evidence retains these cases and disables transfer on unsuitable inputs.

[travel.py](travel.py) tests the prior 25-hour change and saturating seven-day supply trend with a delay across the gauge chord. The inward-only rule in [intrusion.py](intrusion.py) requires a prior lower concentration gradient greater than the opposing 3% scale errors. The tidal travel speed is √2 times the standard deviation of the measured mean velocity divided by π, the positive part of an equivalent sinusoid averaged over the entire cycle. The remote increment is weighted by the predicted fraction of incoming lower current over that travel interval. Its weight cannot exceed the ratio of the tidal excursion to the chord or one. Only earlier residuals or their forecast values are used.

The lower-gauge mean fell from 1,722 to 1,555. Both changes were at Van Sickle. January 2022 fell from 2,556 to 1,634 and August from 1,335 to 1,256. Four other supported cases were unchanged. Delays, scale and one-sample timing perturbations preserved the gain. The August margin over a simultaneous mixture was just six units. There is insufficient evidence to infer a general change to the hydraulic solver.

## Next independent checks

- **Unused by these two studies but previously examined elsewhere:** August 19, September 3 and November 19 of 2026 are potential transfers on the historical deployment archives. The November window is only 332 hours. These are not untouched tests. No new matched QUAL benchmark is established for them.
- **Genuinely independent:** no additional untouched matched issue was confirmed here. Before a new forecast, freeze this rule and controls, retain each published model snapshot, record actual meter receipt times, downstream boundary forecasts and missing revisions. Evaluate days 1–5, 8–14 and every day on identical clocks. Include the raw solver, prior ramp, fading offset, harmonic half step, persistence and separate signal-gated variant. Report the flagged eight and other 35 sites independently. Inspect which gates were actually open along each assumed path.
- **Depth checks:** do not open the reserved May, June or September 2022 periods or 2023 profiles on this evidence. A separately authorized campaign needs concurrent upper and lower meters, currents, stage and station-depth metadata. Test the reversed direction, simultaneous mixture and zero-anomaly controls at a second receiving site. No further dates were opened.

[Inputs and protection](inputs.json) · [Replay and audit instructions](reproduce.md) · [Earlier common observation checks](../bay_tide_supply_20261229/README.md)
