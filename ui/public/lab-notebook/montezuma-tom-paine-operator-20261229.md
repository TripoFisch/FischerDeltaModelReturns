# Does the pump-platform sonde see water from the slough or its model endpoint?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-operator-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Removing the terminal junction from the reported value lowered average error at Tom Paine by 21.6%. Two autumn dates got substantially worse, so keep the existing report.

## Question

At the measured bank location, does finite-volume support or a conservative subcell profile outperform the legacy point blend on identical water?

## Method

Reconstruct concentration from the unchanged seven-cell waterway. Test the mapped location with and without bounded, direction-aware channel gradients.

## Measured

Station accuracy by date, lead and day, behavior under alternate control paths, robustness to coordinate, observation and reporting uncertainty.

## Results

On five supported starts the mean root mean square conductivity error fell from 472.18 to 369.99 µS/cm when reporting the first channel cell alone. Mean absolute error fell from 415.60 to 337.77. Averaged over all 233 supported station-starts, the change would be 433.93 to 431.73. Persistence wins stayed at 96 overall and two at this site. November 19 lacked observations.

The first cell improved only three of five starts. October 18 worsened 14.1% and November 2 worsened 17.5%. Eighteen date and lead-band tests exceeded the 5% limit. Gains survived dropping the most influential observation and scaling measured conductivity by ±3%.

Using a bounded slope only on inflow gave 373.78 µS/cm. Allowing it on both directions gave 375.30. The original linear method at the platform position gave 572.82. Using the junction alone gave 633.32. None passed the displacement and transfer tests.

The first cell reduced modeled swings from 250 to 162 µS/cm on the average within-window standard deviation. A smaller error can partly reflect this suppression. The published location is inside the first half of a roughly 197 m cell.

## Physics

The location blend gives substantial weight to a terminal-junction estimate in a reversing channel. A whole-cell average has different spatial support from the physical sensor and cannot stand in for finer transport.

## Prediction

No additional skill credit. The comparisons alter only a single measurement rule on the same frozen trajectories. The matched archive has no DSM2 comparison at this site.

## Decision

Retain the current operator. Resolve the near-end tracer scale and pressure mechanism before judging a revised point estimate.

## Limitations

These are development periods with conditional boundary inputs. Aerial photographs do not specify mixing or sensor depth.

## Reproduction

Run tp_profile.py for the original and split pairs as appropriate. Use psame and ptwin on October 3, pbase on the remaining starts, and pbranch on August 19 and November 2. Run tp_operator.py with no case arguments.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · The largest average improvement failed autumn and individual lead-band checks. No sensor change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-operator-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tom-paine-operator-20261229.json)
