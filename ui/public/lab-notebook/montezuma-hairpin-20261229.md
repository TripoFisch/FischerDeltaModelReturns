# Do bend losses or incomplete mixing repair the western salt contrast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-hairpin-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Extra resistance in channel 479 narrowed the missing salt difference on all three pilot dates, but slightly worsened water-level error. Two changes to dispersion helped jointly on only one date. No arm advanced.

## Question

Can a local change justified by the western channel shape improve the salt contrast between two marsh branches without degrading the wider network?

## Method

Isolate two estimates of pressure loss and two transport alternatives in the same connecting reach. Require lower site and contrast error at both gauge placements and no larger de-meaned stage error before testing the other three historical starts.

## Measured

Quarter-hour and hourly conductivity, stage transfer from Collinsville, measured and simulated contrast, tide amplitude, issue-value and DSM2 comparisons, concentration and water balances.

## Results

The two western gauges averaged 4,053.96 µS/cm RMS error at agency positions. The error of the difference between them averaged 4,054.91. Adding the missing turns gave 4,050.84 and 4,036.29. Charging every strong turn gave 4,050.12 and 4,031.92.

The stronger change raised the RMS error of one gauge from 2,617.95 to 2,623.27 µS/cm while lowering the other from 5,489.96 to 5,476.96. The tidal amplitude of the contrast rose from 372 to 375 µS/cm against 1,117 observed. This leaves most of the problem unresolved.

The two momentum changes nudged mean water-level error from 0.69583 to 0.69606 and 0.69612 ft. The sign persisted when the known step was excluded. These changes are too small to interpret as a physical loss, but fail the fixed no-increase rule.

Two longer mixing scales kept identical hydraulics. The measured conductivity and contrast improved together on only one of three dates for each. Both scored positions gave the same rejection. Raw, hourly and largest-error sensitivity checks preserved the small average gains at the agency positions.

## Physics

One channel can influence the western salinity contrast, but the supplied salt and water paths remain poorly explained by adjusting its bends and longitudinal mixing alone.

## Prediction

The pilot did not pass. No six-date comparison, independent new-site claim or new DSM2 comparison was made for these four arms.

## Decision

Stop these channel-only hypotheses. Investigate sources, connection paths and storage independently. Preserve the existing hydraulic and transport methods.

## Limitations

The two western gauges are open development data. A pressure change at an internal bend does not identify upstream salt concentration or unmeasured private inlet operations. The wider historical benchmark cannot prove live forecast skill.

## Reproduction

Run hairpin_cases.py prepare and the four listed arms on October 3, August 19 and November 2. Run hairpin_scores.py pilot. A first reporting attempt discarded a key needed by the pressure summary. The receipt check now leaves that key intact. Reused the same trajectories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · All four pilot arms missed the registered admission rule. No transfer windows were run.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-hairpin-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-hairpin-20261229.json)
