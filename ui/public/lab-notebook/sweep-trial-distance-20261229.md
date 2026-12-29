# Is the previous stretch of moving water more informative than a fixed time delay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-distance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Slowing the response in slower water reduced average shear and axial error in all seven groups when applied to speed. It still missed 18 more opposing profiles overall.

## Question

Turbulent exchange can slow down near slack. Could cumulative distance replace elapsed time in the speed lag?

## Method

Retain the existing scalar speed correction with the fitted velocity direction. Replace the fixed relaxation rate with the current predicted speed divided by the mean fitted speed during training, times the same inverse time constant. Start with zero speed two days before training. Separately apply this changing rate to the two-component drag before subtracting current drag. Preserve the prelaunch shear fit and both forecast components. Test exact constant-rate recovery at constant speed.

## Measured

Require no increase in axial or vector speed error over 14 days, days 1–5 and day 14 for each group compared with interaction. Require lower shear RMS error, no axial loss above 5% and no fewer hits or additional false calls at 2 cm/s. Require no worse flood or ebb timing with 90-minute penalties and no mean closure error above 1e−12 m/s. Check 1 and 4 cm/s and campaign omissions. No operational decision from an individual gain. Require non-expansive updates of the carried speed or vector and a fixed-speed discrepancy below 1e−10 m/s.

## Results

The speed-based distance trial lowered 14-day axial error in 58 of 80 launches and reduced group-average error by 0.012 to 0.211 mm/s. The largest shear improvement was 0.448 mm/s in the earlier Bay deployments. The largest individual axial loss was 1.07%.

It gained three correct inland detections while adding 34 false calls. Across all groups it lost 18 correct calls and added six false ones. Carrying the full drag vector over distance instead won 56 launches, lost 17 hits and added 37 false calls. It increased both velocity and shear error in the earlier external surveys.

The constant-speed test recovered the fixed-rate result within 8 × 10⁻¹⁶. The scalar and vector bounds held at each update. The C++ fixed-speed control agreed with the original recurrence within 6 × 10⁻¹⁵.

## Physics

An update based on passing distance changes more slowly when the tide approaches slack. That can preserve a residual motion until the next turn even when the measured layers no longer oppose each other.

## Prediction

The improvement in the continuous velocity measure does not satisfy the alert and timing requirements. Neither choice consistently represents reversals.

## Decision

Reject automatic use of a distance lag. Preserve the broad velocity gain and the failed detection comparison.

## Limitations

Separate follow-up using only the 27 opened USGS starts, the earlier 30 and later nine NOAA coastal starts from modal-return, and the 14 opened sweep-trial stations. Keep the five earlier groups and the two additional groups separate. The original observations, masks, orientation, fitted interaction tide, history and issue cutoffs do not change. Recompute and check scores against the published or sealed controls. No newly held-out instruments or dates here. Exclude all reserved USGS and laboratory cases. Keep the limitations on delivery time and sensor accuracy. Historical fits of velocity at two depths do not establish a change in discharge, salt transport or the operational model.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-distance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-distance-20261229.json)
