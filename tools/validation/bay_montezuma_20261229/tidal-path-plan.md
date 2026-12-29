# Where does the marsh tide get ahead of the measurements?

Registered 29 December 2026 UTC. The two validated marsh-stage gauges
still showed modeled peaks about 20–38 minutes early after correcting
the research CSV clock. That prompted this study. Keep the original UTC
clocks and all input values fixed.

Registered on 29 December 2026 UTC before the indicated numerical trials.
Use the six historical development starts from the Bay hybrid research
archive, Sturgeon v2.1.3 with its guarded salt restart and unchanged eight
excluded sites. The 2026 archives begin on August 19, September 3, October 3
and 18 and November 2 at 08 UTC for 336 hours and November 19 at 12 UTC for
332 hours. Preserve observed boundary reconstructions and all external inputs
except the stated gate changes. No independent holdout. Leave the protected
reserve sealed. No production changes. Compare against the previous margin
control at identical observed times. These replays cannot establish skill on
a live 14-day forecast.

Use the data sources, clocks and checksum receipts of the gate audit. The
DWR operating events were inspected to motivate these tests. A post-issue
operation is never available to the issue-time control. The two outages
are separately identified. Hold the second out of any choices based on
the first. Both are part of a previously examined development period.
Apply logged changes at the first step ending at or after the event.
Use fixed UTC−8 for DSS and CDEC. Test fixed UTC−8 and daylight-aware local
Pacific time for the Excel workbook events independently of salt skill.
Run the daylight sensitivity only on cases where it changes inputs.

## Pressure path

Measure actual Sturgeon water, DSM2 HYDRO where it is archived for
the same issue window, and the observed tide beginning at Martinez,
past Port Chicago and Collinsville, then through the gates to National
Steel. Add independent relative phases at Sherman Island, Emmaton, Rio
Vista and Antioch where supported. Preserve both sides of the gate.
Use the standard gauge coordinates mapped to their original sections.
For NOAA Port Chicago use direct projection of station coordinates
onto the nearest reach of the primary river (436–441) as a sensitivity
alongside the historical conductivity position. Never use salinity
skill or tidal error to select a different station.

Obtain CDEC MRZ, SSI, EMM, RVB and ANH stage, sensor 1, JSON event
series converted to UTC at fixed UTC−8 and masked as in the earlier
clock study. Also try [NOAA Martinez](https://tidesandcurrents.noaa.gov/stationhome.html?id=9415102)
in explicit GMT. Use verified NOAA measurements only. This station can
be distinct from MRZ. Compare archived MRZ forcing with MRZ observations
directly and treat agreement there as a forcing audit only. Inspect
available upstream inflow and station flow support where the package
identifies the same source and location. Do not equate a distributary
gauge and a whole-system inflow. Treat different vertical references
through de-meaned comparisons. Do not score bridge gaps by interpolation.

## Measurements and stopping conditions

Use exact UTC half-hour common observations for comparisons against
NOAA six-minute records. Use exact 15-minute pairs for CDEC-only
checks. Require at least 400 paired timestamps per fit. Fit the same
four simultaneous constituents and trend as the clock study. Report
12.42-hour peak delay (modeled minus measured, early negative), amplitude
ratio, de-meaned water-level RMSE and support. Calculate changes in
phase error along consecutive reaches on the *same support* to avoid
attributing a boundary error to a local reach. Distinguish observations
already used by the model from independent validation.

Prefer archived state when it contains exact water surfaces.
Otherwise reproduce the same native hydraulic control in isolation.
Compare marsh faces against all previously saved baseline samples.
Require agreement within 1e−5 ft in water surface and 1e−4 cfs in
discharge. Require identical prescribed boundary stage at the boundary
node where available. A second matched DSM2 comparison is a hydraulic
replay, not predictive evidence. Stop at unsupported locations. Use
the results to prioritize subsequent physical hypotheses only. No
adjusting the timing of the boundary, forcing or observations to fit
the model.
