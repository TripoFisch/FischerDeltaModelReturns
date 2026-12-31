# Can a surveyed channel carry the pulse without an imposed travel lag?

Registered 31 December 2026 UTC before candidate routing and before selecting or inspecting any later archive storms. Materials include the acquisition and geometry receipts in cache_archive_20261231 and cache_geometry_20261231. Model choices below are frozen for the separate validation protocol.

## Hypothesis and baselines

A steep discharge dependence of wave speed at individual gauges could send the crest too quickly when broad overbank flow is slow. Use the two measured sections, the 61,686 m gauge separation and the same three-day response windows as the archive screen. First examine the 20 earlier development events and the four separately published 2025–26 windows. Do not inspect any 2020–25 outcomes in this experiment. The 13-hour translation is the reference. Keep the one-store and two-store controls and the held downstream baseline. The earlier two-store route is the stronger research comparison.

## Mechanisms

Use the [USACE continuity and wave speed equations](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/channel-flow/muskingum-cunge-model) with a positive downstream flux. Integrate volume by a finite-volume update, taking the outgoing discharge from the current local cross section. Use 32 equal cells split evenly between endpoint sections. Substep with a Courant limit 0.8 and compare the coarser 16 and finer 64 cell results to expose numerical diffusion. Store the difference between status at the beginning and end of each full 120-hour calculation. Bound the speed using the largest incoming or current discharge already seen. No future maximum drives this choice. Hold an hourly or quarter-hour upstream sample over its interval. Start each cell in local equilibrium with the first upstream value two days before the trigger. Leave the initial 48 hours out of scores.

1. Fit uses the independent power laws A = a Q^b directly. Wave speed is Q/(b A).
2. Manning uses the wide-channel exponent 0.6 for area anchored at the surveyed median discharge and its fitted area.
3. Mean transports at the mean water velocity at that median discharge. This is the slow alternative, useful for distinguishing wave travel from parcel travel.
4. Shelf adds storage in the widening margins. Below the median flow Qr use Manning. Above it, suppose the central width continues to convey the moving water and depth increases as (Q/Qr)^0.6. Integrate measured width W = Wr (Q/Qr)^w against this depth. Then A/Ar = 1 + 0.6 ((Q/Qr)^(0.6+w) - 1)/(0.6+w). This is continuous in area and slope at Qr. Width growth contributes to storage without contributing to active conveyance. Qr is an independently measured scale, not an identified bank elevation. This extreme assumption tests the importance of slow side water. No added delay or tuned bank height.
5. A translating shelf uses the measured width relation as above but assumes that the margins convey water at the same velocity as the core. A wide channel at the surveyed width follows Q proportional to W times depth to the power 5/3. With W proportional to Q^w, the resulting area exponent is 0.6+0.4w. Use that relation above the median, matching area there. This is an alternative to immobile margins.

Do not add a source to the cells. To match the earlier comparator, apply the pre-event difference of the two median flows to routed discharge at the outlet only. Report the integrated water adjustment and nonnegative clipping separately. Require internal storage closure within 0.00001 m³. Mark any upstream or routed flow exceeding the survey ranges. No after-trigger downstream measurement may enter the simulator. These are conditional historical transfer calculations with observed upstream input throughout.

## Evaluation and stop

Retain all archive metrics and the complete-event rules. Compare pooled discharge error, mean absolute error, absolute event volume error, rise and peak timing, event counts and missing coverage against the 13-hour reference and the two-store route. Run all methods on matching storms and clocks. Use the native quarter hours on complete events at 32 cells, and the hourly events for mesh refinement. Report how many storms improve against each control and whether each comparison passes the full set of archive gates. Check for gains that disappear when a storm is left out. Require the numerical conclusion to survive the grid change. Distinguish measured water imbalance from numerical closure. No forecast or promotion. A new question requires a different study.
