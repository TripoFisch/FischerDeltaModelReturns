# How much of the Freeport recovery survives a second verifier?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-gap-effect-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Both verifiers supported a repair. The extra gain from the peer was small.

## Question

If the independent continuity check picks an instrument, do the daily gains survive scoring against both histories?

## Method

Keep the solar and local cycle forecast controls frozen. Where a reference is identified, use the pre-jump cycle, anchor to the selected contemporaneous temperature and compare to CDEC and USGS on exactly common hours with 18 or more pairs per day. Compare a pre-jump reconstruction, 25-hour hold and raw solar controls. Report missed hours, both week leads and day fourteen. Keep measurement-only selection distinct from receipt availability.

## Measured

Require improvement against each verifier, no asymmetric input effects and no deployment or general forecast claim from one episode. These may share instruments.

## Results

Across 1,296 common days with 30,691 hours, daily error fell from 2.033 to 1.277°C against CDEC and 1.869 to 0.962°C against USGS.

Using only the preceding clean cycle gave 1.278 and 0.964°C. The peer added less than 0.002°C of improvement in either evaluation.

## Physics

Most of the benefit comes from avoiding an implausible starting point, with little additional benefit from cross-station replacement.

## Prediction

Only one episode and no historical arrival clocks support this result.

## Decision

Keep the local prior-cycle fallback as the simpler research control.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the local prior-cycle fallback as the simpler research control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-gap-effect-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-gap-effect-20261228.json)
