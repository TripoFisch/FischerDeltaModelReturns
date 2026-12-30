# Would the tidal timing improvement survive a delay in the measurements?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-phase-delivery-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The timing adjustment still helped when the gauge and the hydraulic correction lost recent readings together. After a six-hour delay the full-period benefit was only 0.10 µS/cm.

## Question

When the station forecast and the hydraulic update both lose observations, are the benefits of timing-based salt adjustments still present?

## Method

Use only the six previously authorized replays. Preserve the original hydraulic opening fixed to the original issue. Mask all readings later than that scenario permits in the historical launch arrays and pair the remaining slots one tidal day apart, without shifting the hydraulic clock or filling any missing inputs. Use the independently rebuilt station forecast as of one or six hours earlier, advanced to the issue time from salt-delivery-20261230. Also repeat the 30 percent isolated final-reading fault in both the station and hydraulic update histories. Keep the historical forcing limitation explicit.

Compare a uniform level correction against the two phase-confidence measures. Include one alternative using the minimum timing agreement across all available earlier days and another using the square of the proportion of the latest 25-hour history received as a reliability weight for continuous phase only. Both alternatives retain the standard launch mean. Require at least 75 pairs for a level adjustment and two supported cycles for shape. Freeze all predictions and compare nominal arrays exactly to the previous phase controls before opening historical targets.

Measure each scenario versus its own uniform adjustment on common readings and separately on the intersection across scenarios. Retain five days, full period, first and last days, matched QUAL subsets and omission sensitivities. Require improved average RMSE and MAE on both main horizons on four or more dates, no losses above 5 percent and no reduction of QUAL wins. Include failures and change in eligible coverage. Reused starts and a conditional hydraulic replay do not authorize an issued forecast change.

## Measured

Absolute and squared errors by station, location of any losses and continuity at fixed block edges. Include acceleration or degradation under delayed readout.

## Results

The four scenarios had 216, 216, 214 and 216 station estimates. A six-hour delay left 165 eligible shape updates. Withholding readings at the end of a day often left fewer than the required 75 measured quarters.

On the same 208 five-day records, the continuous timing method reduced RMSE from 280.38 to 278.36 µS/cm with prompt reports, 282.63 to 280.63 after one hour, 279.87 to 279.32 after six hours and 295.57 to 293.54 with a faulty last reading. Discounting by coverage or requiring the weakest timing agreement gave smaller gains.

On the same 211 full periods the changes were 305.63 to 304.99, 306.22 to 305.59, 308.09 to 307.98 and 312.25 to 311.62. Every scenario improved both errors on at least four dates at each main horizon. No individual five-day or full-period increase exceeded 5 percent. Three first-day increases did so in each scenario.

The nominal paired replay beat QUAL in 19 of 21 full periods. The one-hour, six-hour and faulty scenarios each won 17. The timing correction preserved the number of wins within each scenario. With six hours missing the matched error rose from 612.01 to 612.22 and day 14 over the shared network worsened from 352.14 to 352.16.

After fixing a module name collision we repeated all 24 forecast sets and every score file, reproduced the original curves exactly and passed 24 tests.

## Physics

Observed shape and timing need enough of the previous tidal day to support a comparison. A sparse history can disable the correction, and an isolated reading can affect both parts of a combined estimate.

## Prediction

These are reconstructed simulations on previously scored dates. Historical reporting delays and hydraulic forcing availability remain unverified. The apparent two-week improvement is small.

## Decision

Keep the continuous method for independent research and test whether it transfers to strictly station-based predictions. Retain the 75-quarter cutoff. No operating forecast change.

## Limitations

The delivery scenarios are hypothetical. Underlying historical forcing cannot establish what was actually available at launch.

## Reproduction

Use the delayed phase guide, verify the full receipt set and compare the original nominal fields before scoring.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · An earlier validation module changed the search path. Imported the registered wave calculation before the older partition module, confirmed identical nominal fields and reran both prediction and scoring stages.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-phase-delivery-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-phase-delivery-20261230.json)
