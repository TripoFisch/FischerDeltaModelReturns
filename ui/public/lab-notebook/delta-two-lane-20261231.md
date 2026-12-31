# Can a divided canal deliver different salt to each bank while preserving its total?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-two-lane-20261231.html) · Forecast verification · 2026-12-31 · completed

Two lanes can carry different water while preserving the channel totals. The modeled peak difference of 17.39 µS/cm inside Railroad Cut shrank below 1 µS/cm at the Middle River branch mouth in the original-stage handoff.

## Question

Can reversible exchange reproduce the well-mixed and sealed limits while changing how a bank sensor might see the flow?

## Method

Use the public 2 m terrain, mapped water and the original 04:45 UTC Sturgeon 2.1.6 publication from 31 December 2026. Hold the published volume and concentration totals fixed. Divide through-flow by surveyed conveyance. Test sealed lanes, reversible transfer above surveyed crests and additional balanced exchange.

Check the same 24 hourly estimates with 30, 60 and 300 second steps and two alternate stages. Keep the observation procedure separate. Test the effects of lagging, halving and removing the incoming concentration difference.

Only when channel 258 feeds junction 121 and branches 144 and 145 both draw, compare complete mixing with each possible lane orientation. Limit the two delivered flows by the receiving branch capacities and conserve incoming tracer.

## Measured

Signed water exchange, bank differences in conductivity and practical salinity, budget errors and changes at two branch mouths. No later gauge measurements.

## Results

Railroad Cut 258 and Victoria Canal 229 and 230 qualified. An internal 450 m survey gap excluded Grant Line. Bacon Island lacked fine survey coverage. No sensor qualified for a bank-only readout.

With balanced exchange the median and maximum modeled left-right gaps were 4.01 and 17.39 µS/cm in 258, 0.04 and 0.22 in 229 and 0.35 and 1.62 in 230. The flow from 259 accounted for most of the signal. With no incoming concentration contrast the signal disappeared.

The branch test applied at 49 of 93 quarter-hour states. At the original stage the largest change at the mouth of 144 was 0.97 µS/cm, and at 145 it was 0.82. Reversing the lane assignments changed the sign. Complete mixing left both unchanged.

All 45 runs preserved the prescribed water and tracer budgets to within 1e−14 after normalization. The maximum difference between the 60 and 30 second steps was under 0.00111 µS/cm.

## Physics

Different depths allow different residence times. A low crest can connect the two paths. Near a junction, the changed load is diluted by the total flow entering an outlet.

## Prediction

No station score changed. A bank prediction needs a verified sensor location and a supported lane at that position.

## Decision

Keep the current solver, split and readout. Seek measured salt and discharge through 259 and the connection to 258 before assigning a path to the branch.

## Limitations

A conditional two-lane experiment cannot validate the channel mean it was given. We did not measure cross-bank head or flow. Each tracer is a volume-weighted proxy.

The nearest qualifying section of Railroad Cut is 300 m from the junction. We tested a handoff with no extra dilution. The computed branch changes are not changes at a gauge.

The survey screens were set after an earlier siting audit. All samples are from a single forecast.

## Reproduction

Run experiment.py using the frozen issue and two DWR grids described in README.md. The nine regression checks use the archived summaries and synthetic inputs.

## Record history

- 2026-12-31 · 11:05 UTC · Registered methods before the first two-lane run. SHA-256 cff3e1f061aff5e994f4d33ddc949297cb6d0137a0db0180f93ba38e800555a2.
- 2026-12-31 · 11:10 UTC · Registered donor sensitivity and junction controls after reviewing the initial results. SHA-256 9da1dee13c9167079d6ba7f7b612007dd44dd5cf7b6f435f622e6a406186a05a.
- 2026-12-31 · 11:13 UTC · Closed as a conditional physics check. No changes to issued forecasts or scores.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-two-lane-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-two-lane-20261231.json)
