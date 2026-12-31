# Where does the water reaching the Tom Paine pump sensor come from?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-terminal-sources-20261231.html) · Delta source attribution · 2026-12-31 · completed

The monitor estimate at the slough head can contain water that never got into the channel. That explains part of the spiky estimate, while sustained autumn channel errors need another cause.

## Question

Does recent water entering the blind end of Tom Paine Slough explain the large fluctuations when we read a junction instead of the nearby wet channel? How much of the observed error can that boundary chemistry explain by itself?

## Method

Use the six existing August to November Delta replays. Check the original water and source hashes. Confirm the terminal connection and assigned salinity source, sign and water balance at every five-minute step. Reproduce the prior 43-site volume average, local cell, reported interpolated location and independently projected estimate at each original quarter hour before interpreting sensitivities.

Tag only new positive flow from bc_151 after the start with unit concentration. Begin with zero tag in the entire network and all other inflows. Keep the hydrodynamics and prescribed sources fixed. Bound the mass residual by 10⁻⁷ of the sum of initial and incoming mass. Check every step for negative tags or tags above one by more than 10⁻⁶. Stop interpreting fractions on a violation. Report terminal node, first channel cell, assigned and mapped points and channel mean separately by net flow sign. This tag cannot identify the origin of water already present at initialization.

Test two deliberately diagnostic changes to the external salt only, a salt-free source as a limiting case and a return at the preceding unmodified terminal cell concentration as an approximation of recirculation without chemical contrast. Preserve all land flows, stores, tide, weather and initial conditions. Interpret each arm as a full nonlinear replay. Do not scale or subtract the passive fraction as if it were a linear salt response.

Freeze all outputs before rereading gauge values. Repeat the prior position, coverage and clock rules and retain all of the original direct benchmark matches where available. Report every qualifying Tom Paine start, the other stations, the earlier reserved subset, and strict reductions versus the original estimate. Check channel error and variation separately from the node and point estimates. Require lower error in a majority of the target starts and lower mean, with no aggregate degradation elsewhere or on the reserved subset, before recommending an independent field check of the source chemistry as an accuracy improvement. Neither artificial source qualifies for release.

## Measured

Water and tracer budgets, inferred fraction of recently admitted water by location and direction, source and terminal conductance, change in errors and within-day fluctuations across all earlier eligible instruments.

## Results

All 24 inventory checks passed across six starts. The maximum relative residual was 1.40 × 10⁻⁸, the largest local water mismatch was 1.42 × 10⁻⁷ m³/s and the tag stayed in [0, 1]. The original 43-site estimates matched before any sensitivity comparison.

The junction contained more tagged water than the first cell in all 24,144 five-minute intervals. When water moved from the terminal into the slough on the August start, 100% of the node water, 7.29% of the first cell and 1.38% of the channel volume on average were new source water. The measured-platform estimate assigns 80.74% weight to the node, compared with 45.12% at the earlier assigned position.

October 18 and November 2 both had 4,032 intervals with water moving toward the pump. The mean instantaneous node mixture still contained 14.76% and 14.22% new source water. None entered the first cell or the rest of channel 185 in either case. Changing the new source could not fix channel errors of 680.64 and 538.55 µS/cm.

Across the five original starts with readings, returning water at the previous control-cell concentration reduced projected error from 575.36 to 358.89 µS/cm, with two losses over 5%. It reduced the first-cell error from 369.99 to 353.57 and channel error from 368.39 to 366.51. Channel error within 25-hour windows rose from 63.09 to 63.31. Keeping the last reading scored 274.77. The extreme salt-free source scored 364.90 on the channel but won only twice.

No channel error changed across 178 other station starts, including 24 reserved cases. All 12 exact DSM2 comparisons retained 351.10 against 443.74 µS/cm, with six strict wins and three wins, six ties and three losses at the 5% tolerance. No paired raw QUAL trace exists at Tom Paine.

## Physics

The measured-location estimate gives 80.7% weight to an instantaneous mixture at a model junction. A conservative water tag appeared there during two autumn periods even though all of that newly admitted source was taken off before it entered the channel. The simulated channel contains no new water from that source on either start. Real pumping and outfall locations could differ.

## Prediction

When water runs toward the terminal pump, the junction contains more newly arriving boundary water than the channel. The gap should be largest when fresh channel water and saltier inflow coexist. Removing only the boundary contrast should affect the node estimate more than the channel average. If other sites or the channel average do not improve, source chemistry alone cannot support a change to the released model.

## Decision

Leave the channel report, prescribed sources, exchange and gate settings unchanged. The recirculated source clears the screen for independent field verification, but only marginally helps the channel. Test the common entrance at Sugar Cut using archived discharge and salt records, then seek real operating and drain chemistry records.

## Limitations

A conservative water tag from the start of a replay does not identify old drainage in the starting field. Electrical conductance is the archived salt proxy. Neither the actual terminal inflow nor gate openings are observed here. The sensor platform is on the bank and its sampling depth is unknown.

The hydrodynamic histories are fixed replays. The recirculation diagnostic uses the previous unmodified model state and has no measured outfall equivalent. November 19 has no target readings in this primary set. The earlier supplementary readings were kept separate.

## Reproduction

Keep the physical and gauge records separate. Preserve the locked sensitivity arrays, their hashes and all source checks before joining targets to old measurements.

## Record history

- 2026-12-31 · Registered the new-water tag and two no-fit source-chemistry sensitivities before reading any new source concentrations or running the replay.
- 2026-12-31 · During the replay a search for bc_151 located the 29 December terminal source, pairing, neighbors and mixing studies. The earlier team had established the daily source, compared alternative allocations and tested local exchange. This study isolates the fraction of new terminal water and the contrast with the old cell at the independent cross-section locations. No method, eligibility or threshold was changed.
- 2026-12-31 · Sealed six unchanged and 18 altered or tagged transport runs, checked clocks and budgets and reproduced the previous comparison. Kept the operational inputs unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-terminal-sources-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-terminal-sources-20261231.json)
