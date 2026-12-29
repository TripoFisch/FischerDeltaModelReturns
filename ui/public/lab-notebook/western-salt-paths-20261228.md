# What brings salt into Dutch Slough and past Emmaton?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/western-salt-paths-20261228.html) · Delta salinity · 2026-12-28 · completed

Most western inflow into Dutch Slough came through the broad route that the starting correction missed. Emmaton was sampled at the junction.

## Question

Do the mapped channels, existing forcing and observations support a supply or transport test? Is the August archive rich enough for a causal start?

## Method

Overlay the frozen directed network on DWR 10 m terrain and locate gauges. Inventory reaches, openings, channel type, external sources and pre-start observation coverage. On the prior-tide control measure signed volume and tracer at both ends of both gauge channels and incoming suppliers with their true directions. Separate tidal and mean error and compare where measurements exist. Check available initialized salt, initial water and boundary sources before a cold-start test.

## Measured

Stop on unsupported topology, changed water, discrepancy in the reproduced gauge series over 1e-5 or unaccounted tracer above one millionth. Use exact aligned samples. Do not infer a missing freshwater source or a levee opening solely from a map. Register any candidate separately.

## Results

All six controls reproduced the earlier 43 series within 0.00001 µS/cm on identical own-solver water. The relative budget residual stayed below 4.5 parts in 100 million.

Channel 215 accounted for 80.7–83.5% of the water routed from the western junction into Dutch Slough. Channel 275 accounted for 16.2–19.0%. Eastern inflow and the small external remainder are recorded separately.

About 99.7% of the inflow routed into the downstream end of Emmaton channel 495 came from 434. The old measurement point sat at that mixed junction. Peaks came 0.94–2.58 hours early.

The August archive starts at zero. The preceding tidal day supports 33 of 35 potential starting gauges without any of the eight verification sites.

## Physics

These are signed, modeled transport contributions at each end. The map shows the broad parallel path and the location of the bank gauge.

## Prediction

No new forecast method was selected in the audit.

## Decision

Test the two western routes, the mapped sampling position and a measured initial field separately.

## Limitations

Use Sturgeon 2.1.3 d4fb95ab plus the registered Franks Tract prior-tide trial. Freeze the cases, observations and historical controls from bay_franks_20261228/receipts.json and native-scores.json (local notebook e9bfa627). Use 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours, Nov 19 at 12 UTC for 332. No information after issue for starting corrections. Eight evaluation sites excluded from the corrections. Every start has been seen. Preserve the protected reserve. Historical forcing can include later reconstruction. Holding uses the latest reading in six hours before issue. No matched DSM2 conductivity prediction here. Report no forecast or production gain from replays.

A modeled share of gross flow at a junction cannot establish net freshwater supply or infer a new levee opening.

## Reproduction

Follow reproduce.md in tools/validation/bay_west_delta_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Test the two western routes, the mapped sampling position and a measured initial field separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/western-salt-paths-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/western-salt-paths-20261228.json)
