# Did the tracer receive the same water as the Clifton Court pumps?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-forcing-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Using the existing hydraulic pump weights brought every Clifton Court storage discrepancy inside the rounding bound.

## Question

Did the tracer receive the same water as the Clifton Court pumps?

## Method

Compare the hydraulic time weights against unweighted pumping on the unchanged saved histories.

## Measured

Measure original changes in pool storage against the recorded opening and direct external transfers.

## Results

Using 60% of the new pump value and 40% of the previous one reduced peak discrepancies from 3,330 to 1.93 cubic metres, from 3,919 to 1.96 and from 20.73 to 2.00.

The count outside the rounding envelope fell from 33 to zero. Equal weights and reversed weights both left violations on each start.

The direct pump columns are also used as instantaneous values in other outputs. Replacing them everywhere could apply the weights twice.

## Physics

The opening and a pump may both change storage. A time weight applied to the pumps in the water calculation must also be reflected in what the water carries.

## Prediction

No field forecast is being scored.

## Decision

Prioritize a driver-specific test of the transfer to transport. Preserve instantaneous tidefile values and verify adaptive steps before retaining a code change.

## Limitations

This is a retrospective water-balance test. The effect on downstream salinity and sediment remains unknown.

The reference is the five-minute hydraulic calculation on three development starts. There is no independent forecast comparison.

## Reproduction

Run the standard library checks on saved evidence or repeat all three replays with the verified input histories.

## Record history

- 2026-12-30 · Registered before comparing water clocks.
- 2026-12-30 · Prioritize a driver-specific test of the transfer to transport. Preserve instantaneous tidefile values and verify adaptive steps before retaining a code change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-forcing-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-clock-forcing-20261230.json)
