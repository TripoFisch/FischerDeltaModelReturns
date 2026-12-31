# Do both restoration pathways enter the same stretch of Miner Slough?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-spur-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

The mapped wetland reduced later flow error at Sutter from 48 to 35 m³/s and at Miner from 99 to 36. The older model with both entries at channel midpoints scored better there, but worse at Ryer. No tested map protected all neighboring flows.

## Question

Can the observed spur, two river connections on reach 390 and a smaller internal opening fix the discharge tradeoffs beyond the island?

## Method

Keep the earlier six hydraulic histories and all station checks. Put the two river intersections on reach 390, trace the lower entrance through a 617 m side channel and retain the two storage surfaces. Use permit widths and an undredged bed. Keep each position and wetted profile fixed before scoring.

Compare the mapped experiment to untreated Sturgeon, same-file DSM2, a river-only numerical control and the previous midpoint trial. Test two other spur sections, a direct link, two translated configurations and their own controls. Retain negative controls, weekly scores and all guard stations.

## Measured

Paired gauge discharge root mean square error in m³/s, centered stage error in metres, strong direction conflicts and individual intake, basin, spur and internal connection water balances.

## Results

All 54 runs converged, with at most six subdivided steps per case. The largest cumulative relative defect was under 6 parts in ten billion for the two surfaces and under 2 parts in ten million for the spur. Pressure residuals were below 0.15 mm.

Across October and November, Sutter discharge scored 34.654 m³/s compared with 48.024 for untreated Sturgeon, 48.034 for the split-only reach and 47.981 for matched DSM2. Strong direction errors fell from 955 to 547 of 5,178. Miner scored 35.819 against 98.730, 98.677 and 98.721, respectively. Both improved over both controls on every later start.

The earlier two-reach trial scored 27.184 at Sutter and 26.946 at Miner. At Ryer the new map did better, lowering 498.325 to 481.211 m³/s. All ten centered level pools improved over DSM2, including Miner at 8.10 against 11.80 cm. Five of ten later flow pools beat DSM2.

The named discharges at Steamboat and Shag worsened from 41.550 to 41.608 and from 94.952 to 95.051 against untreated Sturgeon. Steamboat had two supported later dates. Sacramento above the Cross Channel rose from 73.001 to 75.545, Georgiana from 18.900 to 18.977 and the Cross Channel from 49.610 to 53.545 m³/s. No sensitivity protected both Steamboat and Shag.

Restricting the spur brought later Miner error down to 32.973 and raised Sutter to 35.768. Removing the spur brought Miner to 37.591 and Sutter to 34.403. Translated tests ranged between 33.908 and 35.447 at Sutter and 34.059 and 37.900 at Miner. On the early negative controls the mapped water path increased Miner error from 24.555 to 126.216.

## Physics

The position of a connection changes where the wetland draws and returns tidal water. The higher score of a physically uncertain older alignment cannot justify moving the opening away from the river seen in the aerial survey.

## Prediction

Water storage makes a large improvement in both later cases and their direction errors. The more plausible alignment still failed the neighboring-flow screen. No new operational date was tested.

## Decision

Reject every permanent activation in this trial. Preserve the mapped geometry as a fixed reference for dated hydraulic and high-water checks.

## Limitations

The position and side-channel width come from the old orthoimage and permit figures, and the depths from an early study. None is a surveyed 2026 transect. The two-reach comparison also used different widths. Its differences do not isolate position alone.

These are historical development tests. The operation date and true storage response are unresolved. November 19 ends after 332 hours. Earlier and later dates are scored separately. The same station can share velocity data with the discharge used for comparison.

## Reproduction

Use prospect_reference_20261231 and prospect_solver_20261231 to reproduce the controls. Include the dependencies of both and this study on PYTHONPATH. Run test_mapped.py. For each of six approved dates and nine modes in mapped.OPTIONS, run native_spur.py BASE REFERENCE RAW DATE:MODE with the private exact archive and controls.

Grade with grade_spur.py PRIVATE LAB REFERENCE RAW SCORES PREVIOUS_SCORES. Run verify_spur.py to check the public summaries and all registered decisions.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject every permanent activation in this trial. Preserve the mapped geometry as a fixed reference for dated hydraulic and high-water checks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-spur-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-spur-20261231.json)
