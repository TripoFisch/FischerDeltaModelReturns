# Does water actually move the way the model says at the entrance to Sugar Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-sugar-cut-20261231.html) · South Delta circulation · 2026-12-31 · completed

Sturgeon tied DSM2 on discharge at Sugar Cut and beat holding the last reading. The summer instrument missed many low stages. In autumn both models sent too much water toward the slough on reported samples.

## Question

Is an error in the amount and timing of water entering the slough a better lead than tuning the terminal drain?

## Method

Check the published 37.792860° N, 121.421495° W coordinate against both archived networks, the 10 m Delta terrain and, where available, the 2 m product and aerial imagery. Fix the nearest channel from geometry. Require one uniquely closest channel within 100 m and no other channel within 100 m. Keep the gauge on the common entrance rather than at one of its upstream branches. Establish direction from geometry and DWR evidence before observing outcomes.

Use six existing water archives without changing a flux. Check clock, hashes, channel identifiers and orientation. Estimate discharge by linear interpolation of the two end flows at the projected channel fraction, with end flows retained as sensitivity bounds. Compare the signed speed inferred from the local finite-volume area with the velocity instrument only as a diagnostic. Compare original Sturgeon channel mean and local-cell conductivity. Report stage only if recoverable on the right datum, and keep any shared hydraulic input distinct from a competitor score. Freeze every prediction before downloading measurements.

Request independent CDEC event data for SGA sensors 1, 20, 21 and 100 in duplicate JSON and CSV formats. Resolve observed times using the documented source clock, preserve flags and use only exact matching instants. Exclude conflicting duplicates, non-finite readings and unrecognized flags. Keep negative flow and velocity. Retain each immutable raw response privately. Check for missing days, long flat runs, offset sensitivity, simultaneous discharge and velocity sign conflicts, measured outliers and a single-reading effect. Never choose the sign or the hour by fitted error.

Match original quarter hours from each issue through 336 hours, 332 for the final supplement. Require at least 80% distinct target hours with a valid measurement and 24 exact pairs. Report errors, mean exchange, within-25-hour variation, persistence from no more than six earlier hours where available, and sign agreement both raw and outside a 5 cfs slack band. Separate August and September from October and November. Repeat at hourly targets. Keep records absent from the inherited six-start EC comparison separate. Neither these historical data nor the earlier near-site results are new operational forecasts.

Support weak seasonal inflow as a follow-up mechanism only if both summer starts show inward observed flow larger in magnitude than the computed flow on common timestamps and the conclusion survives hourly sampling, omission of the highest-error reading and the two end-flow alternatives. Study whether available stage, velocity and conductivity give independent support. Separate gauge uncertainty from model errors and report inconclusive evidence.

Use the final five-minute interval ending on each target as the primary hydraulic estimate and the mean of its three component intervals as a timing check. Preserve both neighboring EC cells. For the comparison deduplicate time, require agreeing unflagged JSON and CSV records, withhold the fall-back interval when local civil clocks repeat, and withhold runs of 48 identical consecutive readings. A flagged or repeated value at one sensor does not erase another sensor.

Supplement the flow check by reading the raw DSM2 HYDRO for channel 183 from the same materialized historic input package. Confirm its original digest, topology, geometry, units and timestamps. Apply identical interpolation, sampling and coverage requirements for discharge, inferred speed and timing. Keep each model's boundary conditions, native initializations and seven-day Sturgeon warmup explicit. Label the pair as a conditional hydraulic replay, with the same packaged forcings and potentially different prior history. Do not compare independent stage without both series. No code or observation adjustment may be selected from these results.

The pre-issue August sample revealed a missing flow. August and September counts alone show fewer than 80% valid intervals. Search the matching DWR WDL B95415Q instrument for quality-controlled measurements using its independently documented record dates. Preserve the original CDEC-only comparison. A separate quality-controlled result requires a known clock and units and the same original 80% hourly test. Never fill a gap by interpolation or borrow another station. Compare stage and velocity support separately, with clock checks at ±60 minutes as sensitivities only. Low-coverage fields are diagnostic regardless of numerical scores.

## Measured

Crossing and survey position, mapped direction, flow balance, nonmissing support, mean and varying flow, signed speed, salinity proxy and uncertainty.

## Results

Both network versions placed SGA 19.96 m off the same channel line. DWR’s 10 m and 2 m terrain put its marker within a connected 54 m and 50.5 m wet span respectively at +0.5 m NAVD88. Independent aerial views show a bend immediately north of a side channel. At 203.46 m along the reach the gauge lies just beyond the first 197.21 m cell.

At four qualifying autumn starts with 4,449 common readings, Sturgeon averaged 137.203 cubic feet per second of root mean square error, DWR’s DSM2 HYDRO 137.216 and the last reading 229.520. All four direct comparisons tied within 5%. Both models predicted the opposite strong direction in 666 cases out of 4,440 measured outside the 5 cubic feet per second slack band. Sturgeon reproduced the strong direction 3,718 times. The remaining 56 estimates fell within the band.

Independent retrieval from DWR’s Water Data Library left two qualifying flow periods after excluding suspect or missing values. Over 2,237 paired readings the errors were 124.360 for Sturgeon and 124.369 for DSM2 in cubic feet per second. The same physical instrument contributes to both archives. Signed velocity error against CDEC was 0.138 ft/s for both models. Discharge and velocity are correlated checks.

August and September CDEC flow covered only 217 and 141 of 336 target hours. The mean stage during missing discharge observations was 0.35 and 0.32 ft lower than during reported observations. Inward flow looked weak in the model on those partial records but the registered 80% test failed. October and November had the opposite bias, averaging 56.76 cubic feet per second too far inward on common samples. The variation within 25 hours dominated autumn error.

Across six starts and 7,936 conductivity readings the Sturgeon channel mean scored 142.06 µS/cm, beating 181.20 for persistence in five starts. The local and neighboring cells scored 150.50 and 157.46. No direct QUAL salt comparison exists here. At both November starts the same model flow sampled an hour earlier reduced RMS from 148 to 106 and from 201 to 146 cubic feet per second. This is a timing clue only. Neither timestamp nor forcing was shifted.

## Physics

The entrance gauge is on a bend in channel 183 about 189 m in a straight line from the meeting of Sugar Cut and the Tom Paine inlet. Positive discharge points north toward Old River. Tidal storage affects the timing and the gate on a side arm does not span the whole crossing. A single shift in water demand would not explain the opposing summer and autumn biases.

## Prediction

The model should reproduce tidal reversals better than the average incoming flow through the irrigation season. If it underestimates inward flow, errors in the water supply deserve a test before attributing the headwater error to salt alone.

## Decision

Retain the hydraulic inputs and do not retune a pump or gate. Pursue the autumn timing error using independent stage and flow clocks. Seek better irrigation-season monitoring before testing the net-flow hypothesis. Keep the direct Sugar Cut benchmark separate from any prospective forecast or Delta-wide score.

## Limitations

Discharge may be computed from the same velocity instrument. Their errors are correlated. Sturgeon and DSM2 start their historical simulations on different dates. Their shared forcing packages establish a paired hindcast and cannot establish real-time forecast skill. The CDEC records are provisional and may later change.

Coverage is counted by distinct hourly blocks with at least one valid quarter hour. The four provisional discharge cases include October 3 with 877 usable measurements out of 1,344. The DWR library did not contain a full November 19 flow series. The Sturgeon archive contains volume and mean fluxes without station stage. Both models use retrospective boundary conditions, with different initial histories. This benchmark cannot establish forecast skill.

## Reproduction

Preserve the original geometric and field-output checks before retrieving provisional measurements. Record separate observation digests and public aggregate results.

## Record history

- 2026-12-31 · Registered a distinct entrance-flow and salt test after identifying a previously unscored monitoring site using agency metadata.
- 2026-12-31 · Both native axes place the gauge 19.96 m from channel 183 near its western bank. The 10 m and 2 m surveys support a wet point at +0.5 m NAVD88. NAIP and USGS imagery show a bend and a separate gated side arm to the southeast. The projected position is 0.172 of a six-cell reach, just past the first cell boundary. Save the adjacent cell and a 15-minute flow average as sensitivities to sampling and observation frequency before any replay. The frozen water inputs contain channel volume and step-average discharge but no local stage. Record measured stage as context without creating a stage score.
- 2026-12-31 · After sealing the Sturgeon estimates and checking initial CDEC metadata and counts, located the original DWR HYDRO files in both frozen forcing packages. Registered a separate direct benchmark before reading the HYDRO output at SGA or computing any scores. The primary discharge threshold is unchanged. The frozen water file is Sturgeon’s own solution shared across its sensitivity arms.
- 2026-12-31 · CDEC matched records cover only 217 and 141 hours for August and September. DWR’s catalog lists a B95415Q WDL record through December. Use only WDL quality 1 and 2 for a separate check, require the documented fixed-Pacific clock to beat both one-hour shifts against measurements at the same station, and report other quality counts without filling gaps. Check the distribution of observed stages during missing flow. Require at least 96 simultaneous stage samples, median absolute disagreement below 0.10 ft and lower than both shifts. No scores had been computed when these checks were added.
- 2026-12-31 · Completed the paired checks including documentation for sensor clock conventions, a second DWR data source, full package and topology checks, and independent re-scoring. Kept the original question unresolved for summer and recorded an autumn timing lead for the next experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-sugar-cut-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-sugar-cut-20261231.json)
