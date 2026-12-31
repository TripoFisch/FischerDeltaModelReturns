# Can each tidal boundary keep its original endpoint before starting the extended tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-endpoint-guard-20261231.html) · Forecast verification · 2026-12-31 · completed

Preserving the original 40-minute hold at IJmuiden removed the last physical discrepancy. With floating fields all eight longer networks retained the original overlapping model water.

## Question

Does retaining the existing brief endpoint hold through the old network clock avoid changing IJmuiden and the dependent branches?

## Method

Freeze the original two-day cutoff at the primary station. If a tidal provider ends earlier at a secondary station, reproduce the original constant endpoint through the original cutoff. Refuse to bridge more than the existing six-hour allowance. If the provider covers the original cutoff, preserve its complete series. Use the same fitted tide, with its one-tidal-day residual computed from the actual handover. No shift of a measurement. Use the same stored control and the precision study. Compare native and decoded prefix values, hashes and barrier counts.

Use the same 15-day candidate and check all eight regions. This second handover rule changes only a previously held interval in a fitted extension. Show that all other study clocks produce identical forcing and output. Require zero changed native channel values in the shared interval and zero failed finite, nonnegative and decoded checks before further testing.

## Measured

Channel identity, first and last steps, number of discrepant values in each compared field, and solver wall time.

## Results

Compared the exact supplied input hashes for all eight regions and identified one changed forecast series at IJmuiden. The same seven runs in the precision study supplied the other results, with identical driver content and the same end times. The Dutch network was rerun from the same original snapshot.

All 2,445,952 shared native values across the eight networks were bit-identical in the channel fields checked. All decoded overlap checks passed. Extended fields contained no nonfinite water or negative area, depth or salt concentration. The Rhine run preserved all four barrier closure counts, including 15 at Brouwerssluis.

The Dutch calculation took 48.9 seconds of solver wall time on Bay. Its numerical response was 28,781,664 bytes. This is the cost in an isolated run and does not include production transfer or publication.

## Physics

The primary station controls the earlier run duration. A secondary forecast ending 40 minutes earlier had used its last level through that point. Starting the fitted tide after that hold leaves the original solution intact.

## Prediction

This is a compatibility test. It preserves the first two days and yields a candidate trajectory through the remainder of a fortnight in seven regions. The Bosporus remains limited to the actual supplied horizon.

## Decision

Advance the endpoint rule and the higher-precision fields to integrated worker, archive and browser tests. Keep the established short run available on missing or invalid forcing.

## Limitations

A continued tide cannot predict new storms. Matching the shorter computation is a compatibility result, not field validation.

## Reproduction

Run endpoint.py with the private tidal-network-fortnight output root and a new directory name. It compares stage hashes from both methods and reruns only regions with changed inputs. The bundled results combine that run with the previously checked unchanged regions.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · All shared time steps verified, pending release-path testing.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-endpoint-guard-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-endpoint-guard-20261231.json)
