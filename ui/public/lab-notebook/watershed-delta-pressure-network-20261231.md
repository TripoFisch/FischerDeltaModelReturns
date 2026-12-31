# Does a better Martinez forecast help beyond the entrance?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-pressure-network-20261231.html) · Delta forecast propagation · 2026-12-31 · completed

Across 135,806 stage readings from 17 supported gauges, mean RMS fell 4.53%. All gauges improved on average but September 3 and November 2 worsened. Sugar Cut flow improved only 0.60%.

## Question

How far does pressure modeling help, and where can a better incoming prediction make other conditions worse?

## Method

Use the six previously examined August through November starts, two source packages and the locked ECMWF direct treatment. The control is the earlier pre-issue seven-day fit, even when the historical archive imposed later observations. Hold every other forcing fixed. Use the original time through issue, then interpolate each locked quarter-hour tide to the original five-minute grid. Require exactly identical historical water states through issue, identical orientation and complete signed hydraulic traces. Confirm channel continuity and no negative volume. Reproduce the November forecast start against the prior assessment.

Check the six original southern stage gauges and Sugar Cut discharge. Add Mallard Island and Rio Vista separately, then the eligible mapped event gauges within 200 m where station metadata mention NAVD88. Beyond the original six the fixed list is ANH, LIB, MRU, MSD, MTB, NSL, ORI, ORM, RRI and WCI. Require exact geometry and dual CDEC screening as in the earlier assessment. Distinguish the additional gauges with weak datum support. Report mean-removed errors separately so a fixed vertical reference offset cannot create a change in tide shape.

Retain the six original starts even if a competitor is unavailable. Evaluate only strictly paired observations with 80% distinct hourly support and at least 24 readings. Summarize mean site-by-start RMS, rising and falling level errors, M2 phase, worst site and all individual changes. Exclude no supported outcome by score. Summarize absolute volume and two-ended discharge changes across the entire hydraulic grid and flow-sign changes separately. Model changes without field support are diagnostics.

Require a smaller paired mean stage RMS and inspect every site with over 5% regression. Hold the operational control if mean Sugar Cut flow worsens by over 5%, if any station with at least three starts consistently loses by over 5%, or if states or budgets disagree. No promotion follows automatically. Different boundary input forbids claiming a direct win against the other solver.

## Measured

Paired stage and flow errors across six historical launches, new flow directions and volume consequences on every represented channel.

## Results

All twelve simulations preserved the entire pre-issue water state. Relative channel continuity residuals stayed below 0.000001. The November 19 pressure arm exactly reproduced its earlier trajectory. The unrounded control’s maximum difference from the original rounded DSS trace was below 0.0006 ft at the six southern sites.

Across 102 gauge and start pairs, 69 improved. Mean stage RMS fell from 0.5981 to 0.5710 ft and mean-removed RMS from 0.3451 to 0.3311 ft. Fifty-six gained over 5% and ten lost over 5%. Every supported station improved on average. Cache Slough at Liberty Island was unscored.

September 3 worsened by 1.67% and November 2 by 3.86%. Nine of the ten losses over 5% occurred on November 2. The largest was at Middle River at Undine Road, 0.0537 ft worse. Sugar Cut flow RMS changed from 130.12 to 129.34 cubic feet per second across 4,449 readings.

All 553 channels were retained. Over 26.7 million paired flow samples at channel ends, about 1.30% changed sign. Where both flows had magnitude at least one cubic metre per second, 0.20% changed sign. These are hydraulic differences, not measured errors.

## Physics

An imposed elevation changes tidal storage and the head driving each branch. A pressure correction at one boundary can improve height yet change current reversals or salt transport elsewhere. Comparisons require matching input history, operations and timing.

## Prediction

The pressure-driven boundary should lower mean southern and interior water-level error over all starts. A remaining tidal phase lead is likely because correcting the background level does not repair local travel time.

## Decision

Retain the pressure treatment for a prospective comparison. Keep the operational control and assess the resulting conductivity change before any proposal to change public forcing.

## Limitations

The other historical inputs are conditional hindcast data and reissued weather archives cannot establish genuine forecast availability. A station page mentioning NAVD88 can still contain historic datum changes. Different stations may occupy the same channel.

## Reproduction

Reproduce the exact pressure and no-pressure runs from the previous forecast seals, then apply the linked CDEC and channel checks. The instructions preserve the original arithmetic and two extended river identifiers.

## Record history

- 2026-12-31 · Registered six network starts, ten additional gauges, timing, conservation and transfer checks before acquiring the later gauge panel or conducting the new hydraulic trials.
- 2026-12-31 · Archived 120 additional gauge responses. Corrected handling of the two nonnumeric channel identifiers and restored exact time interpolation before accepting any paired results. The wider test retained the pressure candidate for fresh verification only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-pressure-network-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-pressure-network-20261231.json)
