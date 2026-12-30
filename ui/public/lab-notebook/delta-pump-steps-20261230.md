# Does a divided step change which pump rate a tracer should use?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-pump-steps-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Both Delta readers need to tell the transport solver how they prepared the pump rate.

## Question

Does a divided step change which pump rate a tracer should use?

## Method

Compare the two Delta input paths with direct parameters and uneven, consecutive hydraulic steps.

## Measured

Check volume changes, pump transfer and tracer behavior under paired forcing.

## Results

Four new regression cases exposed the old behavior. The control using only the current flow already passed. The focused set then passed all 46 checks.

The accepted intervals use the right endpoint of the prepared pump parameter. A first divided step holds its first value. Unequal adjacent subdivisions are independent. Raw input samples stay unchanged.

## Physics

A pump must remove the same volume in the water calculation and in the calculation for material carried by the water.

## Prediction

No forecast skill is inferred.

## Decision

Keep explicit pump weighting through both readers and the operation and refinement steps. Keep direct end values for other drivers.

## Limitations

The unequal steps use prescribed subdivisions to check arithmetic. The small pond did not require adaptive subdivisions.

This tests numerical consistency. Forecast improvement remains unverified.

## Reproduction

Follow the methods to verify the saved numbers, run the paired pond and automated tests, or replay the verified histories.

## Record history

- 2026-12-30 · Registered before inspecting the new comparison.
- 2026-12-30 · Keep explicit pump weighting through both readers and the operation and refinement steps. Keep direct end values for other drivers.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-pump-steps-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-pump-steps-20261230.json)
