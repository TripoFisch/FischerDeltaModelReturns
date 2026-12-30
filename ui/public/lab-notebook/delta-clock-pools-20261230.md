# Why does the water in one Delta pool fail to balance?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-pools-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The biggest pool discrepancy was already present before the water was sampled for display. It occurred at Clifton Court, the only pool here with direct external flows.

## Question

Why does the water in one Delta pool fail to balance?

## Method

Audit original pool changes against openings and direct freshwater or withdrawal records before changing the reporting clock.

## Measured

Measure original changes in pool storage against the recorded opening and direct external transfers.

## Results

Across 12,048 five-minute steps at Clifton Court, 33 exceeded the volume and flow rounding bound. Of these, 21 exceeded 100 cubic metres. The largest was 3,919 cubic metres.

Shifting openings or direct inputs by one row did not consistently restore the balance. Omitting the external inputs made the error larger.

Two other pools, Tule Red and Yolo Flyway, had smaller discrepancies outside rounding bounds. Neither had these direct transfers.

## Physics

The opening and a pump may both change storage. A time weight applied to the pumps in the water calculation must also be reflected in what the water carries.

## Prediction

No field forecast is being scored.

## Decision

Keep the original values and check how the hydraulic driver weights each direct transfer before passing it to transport.

## Limitations

The rounding test only covers final file precision. Hydraulic tolerances and prior arithmetic can also leave differences.

The reference is the five-minute hydraulic calculation on three development starts. There is no independent forecast comparison.

## Reproduction

Run the standard library checks on saved evidence or repeat all three replays with the verified input histories.

## Record history

- 2026-12-30 · Registered before comparing water clocks.
- 2026-12-30 · Keep the original values and check how the hydraulic driver weights each direct transfer before passing it to transport.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-pools-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-clock-pools-20261230.json)
