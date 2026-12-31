# Can archived observations restore missing salt forecast comparisons?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-ec-recovery-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Verified histories restored conductivity comparisons at eleven more Delta stations. Across the 22 stations, the older Sturgeon forecasts beat DSM2 at eight. An earlier-history tide estimate often helped but had large local losses.

## Question

Can previous publications show which conductivity observations were really available, and can those observations improve local forecasts?

## Method

Match each Sturgeon forecast to the DSM2 publication with the same issue, release, source run, publication token, location and target times. Require readings after publication, coverage of every forecast day and no duplicate verification readings within a site.

Fit a bounded, four-frequency tide estimate using seven days of readings in an earlier publication. Freeze those forecasts and the separate store and capture tests before verifying any outcome.

Use the original observation store with a receipt cutoff first. Repeat with histories published through the same cutoff, and independently check against the later refreshed store. Compare exact times and hourly interpolation where available.

## Measured

Count station forecasts, supported measured values and wins using scalar root mean square error in µS/cm. Compare only forecasts sharing the same targets. Preserve a separate daily and date-block sensitivity.

## Results

An earlier publication supported 866 of 1,496 station forecasts. The latest store's earlier receipts alone supported 451. Combining them supported 985. Earlier receipts cannot recover the previous study's November launches.

The primary verification covered 600 station forecasts at 11 sites. Published histories restored 1,205 at 22 sites. The 35,744 readings also present in the later store agreed exactly. Issued Sturgeon was closer than DSM2 at 8 of 22 sites in the expanded test.

On 665 station forecasts with enough prior history, the bounded estimate beat Sturgeon at 17 stations and DSM2 at 18. It beat holding the earlier reading at 17 but reduced the paired median error by only 0.46 µS/cm against that simple baseline. The final date block cut wins against both hydraulic models to 13 of 22.

For 98 readings at Grant Line Canal, a 15-minute alignment changed which model won by a tiny margin. Nine of the 22 full-episode error gaps were below 1% of DSM2 error.

## Physics

Mean offset accounted for more than half of squared error at ten sites. Test upstream salt supply and storage separately from local tide and measurement timing.

## Prediction

The sensor estimate remains a candidate. It lost materially at some stations and its advantage narrowed in the last block.

## Decision

Keep issued model scores separate from the reconstructed sensor trial. Retain earlier evidence and test the sensor rule prospectively before using it.

## Limitations

These 68 historical publications from 3 to 16 December 2026 cover ten older releases. A common reference run identifier cannot prove identical forcing vintages. Rolling starts overlap and the date blocks do not provide independent seasons.

Thirteen releases had no target on forecast day 14. The longest lead was 334.96 hours after publication. Exact matching alone loses eleven sites. The ledger has no paired current-meter velocity components.

Conductivity at a gauge cannot establish salt mass conservation or verify water velocity. The same underlying gauges supply both verification archives.

## Reproduction

Run the aggregate checks and synthetic clock guards described in the study notes. For a numerical replay, use frozen copies of the ledger and observation store, and build both sets of sealed forecasts before verifying any values.

## Record history

- 2026-12-31 · Registered the published-history audit before building new comparisons.
- 2026-12-31 · Registered separate verification libraries after freezing the archive-only inputs and before checking outcomes.
- 2026-12-31 · Registered the sensor-clock and residual sensitivity after inspecting the paired scores.
- 2026-12-31 · Completed all receipt, timing and common-support checks. No change to the hydraulic model, live publication or prospective seals.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-ec-recovery-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-ec-recovery-20261231.json)
