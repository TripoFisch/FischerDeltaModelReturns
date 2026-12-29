# Does a bound from earlier tidal variability make the background correction transferable?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/channels-port-confidence-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Requiring three earlier tides to agree before shifting the background kept most of the average gain. Eight full station periods still got more than 5% worse.

## Question

The level-only estimates help regionally but big offsets can overwhelm individual gauges. Does a limit based on local tidal variation help when the earlier daily offset is uncertain?

## Method

Keep the model tide. Test three bounds without choosing by station. Use the common offset outside a 3% sensor margin with five-day decay. Cap the unguarded fading shift at a quarter of the smaller of the previous and first modeled daily standard deviations. Finally use a bounded sustained shift supported by all three earlier blocks and both standard deviations, relaxed over a fortnight. Recheck the same 24-hour outage and 3% high and low sensor assumptions. Report a separate result when the eight withheld locations are forced back to the raw field.

## Measured

Follow the same paired controls, horizon, sample exclusions and station vetoes as channels-port-background. Require lower mean and median, improved day 14 without losing to holding more often, and no weekly or short-period deterioration above 5%. Include late starts, excluded locations and model comparisons. Keep all methods visible and do not combine winners by site.

## Results

With three earlier 25-hour blocks and a 3% margin, the fading adjustment gave 398.41 µS/cm overall and 427.86 on day 14. It beat holding 110 times in 231, and DSM2 QUAL 17 times in 21. There were 8 full and 23 weekly losses greater than 5%.

Returning the eight previously excluded sensors to the original simulation left a regional mean of 411.35 and 106 wins over holding. All gains in the nominal DSM2 win count disappeared, returning to 14 of 21.

Capping the shift at a quarter of the smaller daily spread improved 186 of 233 periods. It gave 426.79 µS/cm with four large full-period losses and nine weekly ones. It beat holding 98 times and DSM2 18 times. Combining both restrictions with slower decay gave 424.59 with five large losses.

## Physics

The earlier level can help estimate a meter reading. Its apparent advantage against DSM2 depends on prior readings from the same locations. No physical salt transport changed.

## Prediction

Smaller changes reduced the number of large errors. None eliminated them, and none of these variants beat a held reading in a majority of full periods.

## Decision

Preserve the original calculation. Test whether independent upstream gauges can identify a shared supply error at locations with no local correction.

## Limitations

The 3% allowance is a sensitivity test. It is not an uncertainty certificate for any particular instrument. The dates were used in method development.

Follow-up on six reused dates after identifying costs of the first set of gauge changes. These are station estimates. A historical readout is not a transport improvement or a live forecast. All original control data and timestamps stay fixed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/channels-port-confidence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/channels-port-confidence-20261229.json)
