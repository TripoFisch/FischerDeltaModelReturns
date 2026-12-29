# Is a cold first water step spoiling the older tracer handoff?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/drain-history-first-step-20261229.html) · Delta water sources · 2026-12-29 · completed

Carrying the older water for five extra minutes before transfer fixed the numerical tracer budget. All input labels still stopped at the originally registered time.

## Question

Can the water be advanced to a solved time before passing labeled water between histories?

## Method

Transfer a river tracer at the original clock and again one or three water steps later. Keep its source timing unchanged.

## Measured

Relative budget discrepancy, handoff loss, station clocks and short sensitivity to changing handoff time.

## Results

On November 2, peak water imbalance at interior junctions fell from 10.95 m³/s on the first step to 0.000494 on the second. Waiting one solved step to transfer cut the later river tracer discrepancy from 4.096 parts per million to 0.00378. Waiting three steps gave 0.00363. Both clock choices lost under 0.015% of marked water in the volume handoff.

With the five-minute handoff, river water that entered 14 to 7 days before the November start accounted for a mean signal of 11.41% at Bacon Island and 7.74% at Middle River over the following fortnight. On the last day these rose to 13.04% and 13.23%. Changing the handoff to 15 minutes shifted the whole-period signals by less than 0.001 percentage points at these sites.

On the independently registered October 18 repetition, the first two maximum water imbalances were 22.00 and 0.000326 m³/s. The later river discrepancy fell from 14.70 to 0.00104 parts per million. The corresponding whole-period labels were 21.56% at Bacon and 8.35% at Middle.

The November drainage repetition reduced the later discrepancy from 3.89 to 0.00149 parts per million. This earlier drainage accounted for a modeled 0.82% at Bacon and 1.35% at Middle. All four corrected runs kept their original quarter-hour station timestamps and passed the budget, volume and positivity tests.

## Physics

The initial flow guess is not balanced at all junctions. The first solved record is much closer to balanced. Advancing the handoff by one record preserves the source interval while bypassing the imbalance.

## Prediction

Tracer conservation is a numerical check. The age signal has no equivalent direct field measurement in these replays. It does not establish better conductivity forecasts.

## Decision

Use the solved-time handoff only in further research. Check additional dates and starts before considering a restart change.

## Limitations

The overlap is modeled water from two conditional development replays. Other dates need independent tests.

## Reproduction

Run the accompanying source study scripts from the guide against trusted experimental histories. Verify the compact evidence independently.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · After the November river test, registered one fixed-clock replication on the other date and one on the drain label.
- 2026-12-29 · Repeated the original river transfer on two solved clocks. Registered a fixed-clock replication and checked the second date and the drainage source.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/drain-history-first-step-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/drain-history-first-step-20261229.json)
