# Reading a gauge, moving salt and keeping time

Use the [matched controls](mechanism-checks.md) and earlier initialization studies. These tests can change predicted observations in two separate ways. One recalculates the concentration carried by the water. The other only estimates a gauge reading after a forecast has been saved. All comparisons using later hydraulic boundaries are historical replays. A sensor-only result reverts to the conditional hydraulic estimate in rows without supported history, so inspect the active subset for the pure measurement-only comparison.

## Timing

Run `python -B pairclock.py verify`. The isolated two-volume difference has an analytic exponential decay. Its average weights the end value by 1/(1 − exp(−r)) − 1/r, where r is exchange rate times step duration times the sum of reciprocal volumes. Use a series expansion near zero. With several faces and changing volume this remains an approximation. Use the minimum volume in the Courant test and the time-centered volume for the pair estimate. The code keeps the original banded solution and uses a single common exchange for each face. The maximum permitted explicit depletion is unchanged.

For the six primary dates run `python -B pairclock.py DATE TAGS` in these sets.

| Group | Tags |
| --- | --- |
| dualclock | medecontrol medicontrol medhalfclock medtwothirds |
| localclock | soloface soloexact solostiff medface medexact medstiff |

The first local option preserves the centered time step. The second uses the smallest positive step count for that weighted flux. The third uses the advection clock and moves more of the exchange onto the implicit side only where necessary. Med uses the locked moving plus weekly channel analysis. Solo uses the unedited analysis. Hashes check both dates and arrays. An early concurrency test tried to read a missing weight when two groups wrote the same preparation file. Each group now has its own work path. The affected August group was rerun from the start. Repeat the scoring loop for both groups and run `python -B branch_metrics.py clocks`. Use at least 24 readings per comparison in every derived table, including day 14 where a few sites have only 19 readings.

For sep18, run pairclock.py with soloecontrol soloicontrol solohalfclock solotwothirds and then all tags in both sets in one process. For evaluation invoke september_scores.audit with the list cloudzero, medflow, then the 14 tags in the order just given, and the output prefix crosssep. The original concentration and combined initial estimates must each match their earlier saved control exactly. This additional date is disjoint but has been examined before. No DSM2 overlap is asserted for it.

## Meter comparisons

Use `python -B pointwave.py freeze ideal high low early late daygap missing spike`, then replace freeze by score for all eight scenarios. Then run `python -B pointwave.py coverage`. The compare-to-hold column uses the existing last six-hour reading rule. A forecast issued from a 25-hour mean or a lunar-day estimate is a separate comparator. No code updates a forecast using its later readings. A local mixture can only use a prior forecast after its last target time. A completed Sep18 enters the later rolling training set, never an earlier one. All results are shown against the unchanged release in original site order. The last November replay stops four hours early. Keep the paired times and flag missing days.

Each lunar day is 24.8412 hours with two harmonic pairs. The same coefficient across earlier days supplies a rough measure of reliability for each component. The method requires at least four well sampled cycles and the most recent one. The first mean and median use earlier observed values. Centered filtering uses only the computed trajectory in a 99-sample window. The method named rate shrinks the predicted background change by the ratio of between-cycle signal to total variance after allowing for noise. The inverse arm reverses that weight. The selfmix weight minimizes previous completed squared losses at that meter. The comparison also tests other meters alone and a fixed half share. No extrapolation outside the convex combination is allowed. The first available estimate without earlier evidence uses equal weights.

Interval radii are empirical 80th percentiles of unsigned earlier forecast errors relative to the prelaunch root mean square reading. Each station-start contributes 101 equally spaced quantiles. The empty first estimate is excluded. Report equal means of measured fractions and median half-widths at each lead. Excluding earlier observations from the same meter when forming the interval is a sensitivity analysis. A day with no recent data receives no local estimate.

Run `python -B effect_clock.py lock` and, after it completes, `python -B effect_clock.py assess`. The field remains fixed while the readout is stressed. A date's field digest, eligibility and timing are checked independently of these local estimates. The motion, onset, robust last-reading rule and impulse formula are those in the earlier renewal trial. Its previous nominal predictions must match bit for bit. This comparison cannot assign point estimates to an unsampled bank or establish improved fish habitat.

