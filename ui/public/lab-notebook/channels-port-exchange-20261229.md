# Can counterflow within a tidal excursion supply the missing salt at Port Chicago?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/channels-port-exchange-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Allowing fresh and salty parcels to pass each other improved Port Chicago on all six starts at both sample locations. Longer exchanges moved too much salt elsewhere.

## Question

On the three matched dates, mean error within 25-hour blocks accounts for most squared error. Test whether unresolved two-way exchange between fresh and salty water can narrow it at both station positions without retuning a meter.

## Method

Rebuild the six start states and repeat transport on the original water. Keep all boundary and initial concentrations unchanged. Add equal-volume parcel exchanges around channel 438 and on the connected route to the saline boundary. Estimate speed from half-depth internal wave scaling and the EC contrast. Test a nearest-cell stencil, exchange over a quarter excursion with two assumed depths, and a reversed time-order numerical control. Divide parallel flow paths by their cross sections. No measurements enter the new flux. Preserve conservative volume and tracer accounting, nonnegative tracer and both sampling positions.

## Measured

First reconstruct all 43 original sensor series, paired with the six warm starts and eight excluded gauges. Require relative salt residual below 1e-6, identical water, finite nonnegative tracer, no extra >5% weekly damage at any measured station, lower mean and median error, no loss to holding or DSM2 on identical periods. Check km 66 versus nominal PCT separately and count failures on the fixed windows. Retain all starts and failures.

## Results

Thirty network replays included six original controls. Every 15-minute reference value matched at all 43 sites. Concentration stayed nonnegative and relative salt residual was at most 4.56 × 10⁻⁸.

With a 10 m assumed depth, the nominal Port Chicago mean error fell from 2,458.06 to 2,238.69 µS/cm. At the surveyed position it fell from 3,608.83 to 3,204.32. Regional error rose from 433.93 to 454.58 µS/cm. There were 38 full periods with losses above 5%. Wins over holding fell from 96 to 92 of 231.

Using 5 m gave 2,276.95 at the nominal location and 447.38 regionally. Reversing the operator order left the regional error at 447.33 µS/cm.

Exchanging only between immediate neighbors gave 2,423.62 and 3,566.62 µS/cm at the two positions. Regional error edged up to 434.00. Against DSM2 QUAL the nominal mean was 849.07 versus 859.41, winning 15 of 21 and 10 of the 15 better matched comparisons. Holding was beaten in 96 of 231 periods.

## Physics

Two-way flow can move salt without a net change in discharge. The local gain and the losses farther inland imply that assigning one excursion to connected channels misses constraints on the route.

## Prediction

Changing the order of the calculation made little difference. Even the nearest-neighbor estimate failed to improve the regional mean.

## Decision

Keep the reference. Test the distance that two layers can move in opposite directions before a junction or a strong current stops them.

## Limitations

The reported errors at km 66 and at the reporting position have different spatial support. Only the nominal series is compared to DSM2. The historical results cannot establish the true section depth or a sustained inland current.

Reused historical forcing, not an issued forecast. No protected dates. Equal volumes represent a hypothetical baroclinic pathway. Approximate EC to density slope, assumed depths and effective excursion do not constitute a measured section. This tests the scale and direction of the effect. No automatic promotion.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/channels-port-exchange-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/channels-port-exchange-20261229.json)
