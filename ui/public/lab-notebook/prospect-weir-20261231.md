# Can spring tides reach the high-level connection at Prospect Island?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-weir-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

The unmodified river can reach the design overflow elevation. In the final replay the model rose above the nominal crest for 51.7 hours of 332.

## Question

How often would the two-opening approximation miss a possible third path into the marsh?

## Method

Compare simulated level at the two ends of upper Miner channel 389 with the public permit crest of 7 ft NAVD88. Use the driver and DWR reference convention and exclude the initialization period from river exposure. Reconstruct crossing durations by linear interpolation.

Calculate ideal critical-section indices assuming no tailwater. Check the effect of approach velocity and ±10 cm head changes. Keep the basin-wide extrema including warmup separate from the river timing.

## Measured

Threshold duration, stage and ideal critical flow index at five-minute sampling, with a separate whole-run upper envelope for both basin experiments.

## Results

At the upstream junction the August start never crossed the nominal crest. September reached it for 4.98 hours. Exposure in the October 3, October 18, November 2 and November 19 records was 3.99, 17.58, 14.70 and 51.73 hours.

In the final 332 hours, maximum head was 0.45 m and the inviscid index peaked at about 157 m³/s. Accounting for approach speed changed exposure to 52.35 hours. The 10 cm upper sensitivity gave 76.79 hours and a 212 m³/s peak. At the other end of the reach the nominal duration was 47.36 hours.

Both wetland simulations had northern surface maxima below the crest through the October 3 experiment. Both exceeded it on their full October 18 and November trajectories. These basin envelopes include warmup and cannot establish a particular time of overtopping.

## Physics

The vertical threshold deserves a coupled test. The basin can rise too, so tailwater could reduce inward discharge or reverse it on recession.

## Prediction

These are exposure and ideal flow indices. The model contains no new discharge through the structure in this screen.

## Decision

Test the permit structure as a reversible connection with both water levels. Keep its operation disabled.

## Limitations

The permit and the historical model share a published NAVD88 convention. The HDF stage data carry no independent datum attribute. See prospect_overflow_20261231 for the driver, version and boundary checks. No independent crest or local gauge survey was recovered.

The actual section, obstructions, installation day and receiving basin level at each instant are unresolved. The sensitivity shifts are assumptions. Peak and duration results apply only to these numerical replays.

## Reproduction

Follow prospect_reference_20261231 to supply the six earlier water histories. Run test_overtop.py then overtop.py OUT. After both native studies, run overtop.py OUT SOLVER_SCORES SPUR_SCORES for the separate basin check. Verify published results with verify_weir.py.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Test the permit structure as a reversible connection with both water levels. Keep its operation disabled.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-weir-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-weir-20261231.json)
