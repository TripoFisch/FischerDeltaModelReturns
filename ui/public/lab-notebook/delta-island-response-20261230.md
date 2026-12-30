# Does splitting the current around the island at Turner Cut help through a full tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-island-response-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Changing the path length explained most of the reduction in average flow error. The island alone did very little to correct the tide.

## Question

Does splitting the current around the island at Turner Cut help through a full tide?

## Method

Test a time-dependent network, a single revised channel and a fork with the same total water inventory.

## Measured

Compare paired discharge, direction, tidal timing and centered stage on the seven open development replays.

## Results

Over 9,293 Turner Cut readings, flow root mean square error was 55.75 cubic metres per second holding the most recent reading, 43.33 in the original and 41.18 with a single revised path.

Splitting the revised path brought error down to 41.08. However, the median absolute timing error grew from 85.81 to 87.32 minutes.

The unchanged branch reproduced the original flows to within 4.42 billionths of a cubic metre per second. The peak free junction balance error was below 9e-14 cubic metres per second.

## Physics

A reversal can send water back toward a different branch. The branches need consistent flows and a shared clock to carry water through a junction.

## Prediction

No field forecast skill is inferred.

## Decision

Keep the solver as a diagnostic. Reject both path changes for operational use because the flow direction still disagrees with the gauge during the rise.

## Limitations

The network response is linear outside the fork and uses the original operations. The effective driving pressure comes from the original flow, so it cannot independently fix an upstream forcing error.

This diagnostic uses reconstructed inputs. It does not measure forecast performance.

## Reproduction

Follow the methods to check the summaries or repeat the five-minute hydraulic response using the seven verified development histories.

## Record history

- 2026-12-30 · Registered before inspecting the comparisons.
- 2026-12-30 · Keep the solver as a diagnostic. Reject both path changes for operational use because the flow direction still disagrees with the gauge during the rise.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-island-response-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-island-response-20261230.json)
