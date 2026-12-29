# Where should two-way exchange stop around the Port Chicago section?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/channels-port-throat-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Stopping exchange at junctions or in strong currents reduced the regional penalty. None of the four limits brought the regional mean below its starting value.

## Question

The long jumps improved all six Port Chicago periods but damaged the regional result. Did we let a local exchange cross too many junctions or persist when throughflow would overwhelm it?

## Method

Re-use unchanged hydraulic starts from channels-port-exchange. Keep the five metre scale, half-depth internal wave speed and quarter excursion. Test jumps entirely within the 438 section, jumps inside individual reaches with no node crossings, and a two-way passing limit on the original routes. In the last arm reduce exchange to the part of the internal wave speed exceeding throughflow speed at both donors. Also test adjacency on 438 only. No local gauges in the flux. Evaluate the cases in separate copies.

## Measured

Recover the original solver controls from the first run. Require the same six water checks, salt residual below 1e-6, both Port Chicago locations improved, no weekly or short-window harm above 5%, lower regional mean and median, improved week two, at least the same hold and matched QUAL wins, plus all failed sites retained. Check the earlier short reach methods as controls. Report changes below meaningful resolution.

## Results

Another 24 transport runs reused the six unchanged controls. Minimum concentration was zero and relative salt residual stayed below 4.49 × 10⁻⁸.

Within channel 438 the longer jump gave regional error of 436.00 µS/cm. Restriction to individual channels gave 439.27. Immediate neighbors in channel 438 gave 434.02, improving the surveyed site six times and the nominal site only once. The control was 433.93.

Allowing exchange only where the internal wave outruns both currents gave 434.45 regionally. It improved the surveyed position on all six starts and the nominal position on five. It beat DSM2 QUAL 15 times in 21. No weekly loss exceeded 5%, but day 14 at Mallard Island on the October 3 start worsened by 5.12%.

## Physics

Constraining the path helps limit extra salt delivery inland. A rule based on depth-averaged current cannot determine the competing near-bed and surface speeds at slack water.

## Prediction

The regional mean and last day both worsened under each restriction. The identity of the sampling position matters even for the smallest effect.

## Decision

Reject all four restrictions for operation. Check vertical shear and the phase of the lower current against independent measurements.

## Limitations

A small positive or negative score difference can be below the resolution of the site and gauge records. Preserve both positions and the failed short window.

Follow-up motivated by shared outcomes. The water and salt inputs include historical forcing. Diagnostic hypothesis only. No untouched starts or newly measured cross sections. No automatic activation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/channels-port-throat-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/channels-port-throat-20261229.json)
