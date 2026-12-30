# Does a changing pump remove the same water in both calculations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-pump-driver-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Changing withdrawals were counted at different times. Matching the pump volume in the two calculations restored an almost uniform tracer.

## Question

Does a changing pump remove the same water in both calculations?

## Method

Test a changing pump in a gated pond with the operating driver and a tracer of known concentration.

## Measured

Check volume changes, pump transfer and tracer behavior under paired forcing.

## Results

All 12 changing cases improved. In the other 12 cases the rates were steady or the full current value was already correct. Those results matched exactly.

With double precision the worst step missed 47.57 cubic metres before and less than a millionth afterwards. The starting storage error fell from 26.05 cubic metres to zero. Single precision left up to 0.0076 cubic metres per step.

The worst departure from concentration 300 fell from 3.8342 to below 0.000026. The relative tracer budget error stayed below 0.000000012. Neither the current rate alone nor a simple average matched the pump in the affected cases.

## Physics

A pump must remove the same volume in the water calculation and in the calculation for material carried by the water.

## Prediction

No forecast skill is inferred.

## Decision

Keep the correction for readers that prepare weighted pump rates. Preserve the instantaneous input records.

## Limitations

The synthetic pond uses linearly interpolated 15-minute inputs. Initial harness attempts had a missing variable and an unsupported five-minute source interval. Those runs yielded no comparison.

This tests numerical consistency. Forecast improvement remains unverified.

## Reproduction

Follow the methods to verify the saved numbers, run the paired pond and automated tests, or replay the verified histories.

## Record history

- 2026-12-30 · Registered before inspecting the new comparison.
- 2026-12-30 · Keep the correction for readers that prepare weighted pump rates. Preserve the instantaneous input records.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-pump-driver-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-pump-driver-20261230.json)
