# How much of the starting heat survives after a week in the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-water-tags-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

By week two about 70% of the water at six gauges had been inside the Delta from the start. Just 33% of the imposed temperature difference remained. Water can stay in place while it gains or loses heat.

## Question

Can the water at a gauge be mostly old while its temperature has already changed?

## Method

Trace initial, marine, drainage and other incoming water separately and compare their persistence to two opposite temperature pulses in identical flows.

## Measured

Water fractions, temperature sensitivity, nonlinearity and independent volume and heat balances.

## Results

All seven starts showed a smaller temperature response than retained-water signal in the second week. Averaging the six channel means at each start, 99.5% of the initial water signal remained on day one, 90.8% on days two to seven and 69.7% in week two. The paired thermal response was 95.3%, 67.1% and 32.9% respectively.

The three eastern locations retained more of the starting water in week two on every start, averaging 80.8% against 58.6% in the west. The corresponding temperature sensitivity was 38.4% versus 27.3%. The initial water label averaged 84.1% at Turner Cut and 29.8% at Rio Vista. Marine inputs averaged 30.7% at Mallard Island and less than 0.1% in the east.

The largest mean departure of the paired midpoint from the control was 0.0035°C or less. All channel temperature controls and warmups matched. The 28 passive balances closed within 1.38 parts in a hundred million and 21 heat balances within 3.8 parts per billion.

The four numerical labels missed unity by up to 1.43 percentage points somewhere on the network, failing the one-point criterion. The largest miss at the six comparison channels was below 0.029 percentage points. One tag reached 1.000000112. None was clipped or adjusted.

## Physics

Water can exchange heat with air without leaving the channel. Slow replacement does not imply preservation of temperature. A degree added to the entire network is a sensitivity test and cannot represent the travel path of an individual gauge correction.

## Prediction

No observed source fractions or temperature perturbations were available. These calculations cannot establish forecast skill.

## Decision

Keep the old-water and heat responses as approximate diagnostics. Withhold exact source shares across the network and test the effect of independently limiting tracer transport.

## Limitations

All results are conditional on reconstructed hydrology. The marine label marks entering boundary water, not all salt-bearing water. The other category includes minor supply ports.

The intervention targets water only. It does not change bank temperatures or inflowing temperatures and does not include a coupled sediment heat reservoir.

Channel averages can differ from individual point readings. The labels are numerical responses rather than measured pathways.

## Reproduction

Use the pinned heat histories listed in the README. Run trace_heat.py for all seven starts, then summarize.py and audit.py. The thermal and water curves are evaluated over 9,344 quarter-hour steps per channel.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep the old-water and heat responses as approximate diagnostics. Withhold exact source shares across the network and test the effect of independently limiting tracer transport.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-water-tags-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-water-tags-20261230.json)
