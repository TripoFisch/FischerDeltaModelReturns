# Rivers, Delta, Bay and ocean: where the model works and where it fails

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/20261204-model-quality-by-type.html) · Whole-system quality assessment · 2026-12-04 · completed

The December 4 assessment remains the historical baseline. The December 6 follow-up reduces artificial spreading in controlled Gate transport tests and isolates a hydraulic timing instability, while new frozen salinity scores still favor a daily-repeat baseline. Sacramento closure, measured Gate profiles and offshore return remain unresolved. Each dated result keeps its original support; numerical gains are not pooled with forecast scores.

## Question

How good are the river, tidal Delta, Bay, inlet and offshore components; which problems should we fix first; and what would demonstrate improvement against observations and other models?

## Method

Retrospectively inspect retained results and current interfaces, with source inspection at b0f8f6534899b89f166c0e2260b6be4eb5fc0246. Preserve each experiment's actual source version, observation mask and calibration history. No fresh preregistration, score or experiment is invented for this synthesis.

Separate conserved numerical quantities from environmental accuracy; known-forcing historical replay from forecasts issued before observations; spatial holdouts from temporal holdouts; and reused development events from newly selected cases.

Compare actual matched quantities against raw source models and strong simple controls. Keep depth, datum, units, support and per-station harms visible. The default Delta flow path remains external; separately evaluated own-water variants are not silently treated as the default.

Include Rhine and Maryland tracer tests and Rhine/Columbia estuary comparisons as transfer evidence, without transplanting their coefficients or claiming that every repeatedly analyzed holdout is still untouched. Verify source-model horizons and NOAA criteria against official technical sources.

6 December follow-up: append completed overnight numerical and observation-arrival evidence to the dated assessment, keeping the earlier experiments and source versions intact. The follow-up report distinguishes new numerical accuracy from unchanged regional prediction limitations.

## Measured

Existing river volume residuals, native and tidally filtered discharge errors, crest/recession timing, full tracer arrival curves, missing-forcing support and numerical conservation.

Existing salinity initialization and matched-reference errors, station harms, tidal amplitude and phase, Bay profile contrasts, offshore surface-current vector errors and published forecast lead coverage.

Whether each comparison establishes numerical correctness, a conditional historical improvement, a documented holdout benefit, or as-issued forecast skill; whether public benchmark inputs are genuinely independent measurements.

## Results

Rivers: the November upper Sacramento residual is -69.54 m3/s across exactly 246 covered hours. Tested clock shifts alter it by no more than 0.81 m3/s; these checks do not exclude unmeasured rating errors. Mainstem storage reduces the upper residual to -57.57 m3/s but worsens the lower reach. This uses old gauge-section widths and a tangent storage approximation, not a current survey of connected channel/floodplain storage. Canal data are missing, not zero. Budget attribution remains the priority before calibrating routing to hide a residual.

Two independently selected winter local river pulses give a mixed timing result. New routing reduces native RMSE from 71.13 to 69.06 and 65.64 to 65.39 m3/s against the stronger old central-transit absolute baseline. January crest error improves from four hours late to one early; February worsens from one to five hours early. Separate upper selection found no complete eligible pulse among 228 candidate origins, so upper travel is not validated. Retaining state across missing input improves availability but leaves common-support RMSE essentially unchanged.

Spills: flood-wave timing is not particle travel. Maryland bridge-velocity experiments predict final centroids 27.76 versus 69.30 observed hours in one Antietam case and 56.47 versus 110.69 in one Monocacy case, although some Conococheague cases are close. Shape-only tests use measured dye-centroid speed and cannot validate that speed. Continuous parcel-state benchmark corrections help average curve shape modestly but retain seed/timestep regressions.

Delta: our uninitialized own-water salinity loses to raw QUAL in three of four reused aggregate comparisons and worsens 24 of 32 station-events. Strong recent-mean and daily-repeat baselines win the first three windows; models win the storm. A once-only pre-origin gauge initialization lowers absolute daily errors in three historical cases, but worsens the storm aggregate from 523.13 to 538.76 uS/cm and several western stations. No post-origin gauge was assimilated, yet future forcing was known; this is not fourteen-day issued skill. All ground cells remained dry in those tests, leaving flooded salinity unvalidated.

Martinez's completed native-cadence experiment lowers aggregate daily error by 0.51-2.11%, concentrated near Port Chicago. It improves 13/32 station-events and worsens 19 below the material-harm threshold; interior aggregate error worsens in three windows. Emmaton's roughly 2.27-2.86-times observed tidal amplitude and 1.58-2.31-hour early phase remain. All 27,428 independent arithmetic checks passed, including masks, station/daily metrics, aggregate/regional panels and budgets. The old-boundary QUAL comparison is not an equal-input solver win. No production adoption is claimed.

The separately completed Emmaton diagnostic uses original archived HYDRO water and unchanged concentration inputs. Sampling an adjacent channel cell instead of the ordinary junction reduces centered RMSE from 887.73/1087.82/1219.80/717.32 to 741.73/897.63/1000.27/612.92 uS/cm across the four reused windows. This changes only the diagnostic operator, not the simulated state or forecast; a cell average is neither an exact observed point nor QUAL's moving parcel. Tidal amplitudes remain 1.79-2.25 times observed and 1.46-2.14 hours early. Smaller transport steps and 100 m cells worsen this centered error in every window under both operators. Across all stations, 100 m improves 25/32 daily-MAE panels and analytic Gaussian tests, but retains seven station harms and a slightly worse storm aggregate at 5.6 times CPU cost. The exact old baseline reproduced, and 571,520 independent numerical comparisons passed. The original raw inventory-gate failure remains recorded. An explicit amendment accounts for imposed junction-water imbalance and applies the unchanged numerical tolerance to the unexplained remainder without altering state. These findings narrow the cause but do not deliver a promoted transport improvement.

Bay: 194 short prospective temperature pairs at 11 stations give RMSE 0.354 C versus source 0.925 and persistence 0.432. Salinity has only 16 China Camp pairs: 2.062 PSU versus source 7.361 but persistence 1.657. In the 27-cruise raw-source profile audit, North Bay contrast RMSE is 4.95 PSU, Central 3.87 and South 1.20. These source profiles precede our correction, and South Bay absolute salinity still has large errors. A uniform station offset cannot restore missing vertical dynamics.

Inlets and offshore: surface-current radar agreement is mixed, including about 40 degrees of rotation around the Bay/coast join. WCOFS assimilates radar, so historical agreement is not an independent source-model holdout. Numerical discharge matching and return-capable parcels do not create a conservative two-way ambient water/salt/heat model. No observed full Golden Gate exit-and-return test validates spill return probabilities, and outer-domain departure cannot mean permanent removal.

Cross-region evidence: Rhine geometry/storage changes improve documented held-out tidal RMSE from 0.074 to 0.059 m and lag from 15 to 5 minutes, but mean-level bias worsens. Waal-fitted tracer exchange improves held-out Lek normalized curve error from 0.076 to 0.049 in the same release, while a related storage rule fails the four IJssel lag checks. Columbia's own tide loses to SSCOFS at all four matched comparison stations; its prospective ledger is too sparse to rank estuary skill.

Horizon: the December 4 prospective contest verifies no day-two-or-later targets; maximum elapsed leads are 17.47 hours in Bay-Delta, 12.37 in Rhine-Meuse and 13.39 in Columbia. Native Bay/ocean forecast support is 48/72 hours; later fields are extensions or holds. The checked HEFS issue has 336 upper-gauge hours but only 252 through the coupled handoff. Day 14 is an exploratory conditional outlook, not a demonstrated reliable whole-system forecast. Display certainty weights are not calibrated probabilities.

6 December numerical follow-up: in the reversing-current transport control, dye outside its original support falls from 48.31% to 25.84%, and beyond the additional 250 m buffer from 29.26% to 8.36%. All 96 prescribed-carrier groups improve. All 94 coupled accounting cases complete, but the hydraulic timing anomaly remains and changed salt feeds back on currents. The default native witness remains exact; no new regional solver default is selected.

6 December observation follow-up: the actual 11:05 UTC salinity capture contains 223 matched pairs across eight sites. Free/initialized/native-cadence MAE is 441.50/472.37/486.14 µS/cm versus 229.75 for 24-hour repeat. Earlier accepted pairs are unchanged. New support exposes harms, particularly native versus free at Port Chicago; this is early day-one evidence, not later-lead skill. The linked follow-up report provides the latest snapshot and remaining tasks.

6 December hydraulic follow-up: all 22 distinct adaptive midpoint controls meet the predeclared 2.5% maximum weighted state-error target, with a worst error of 1.60466%. The finer fixed control reaches 10.9206%; adaptive integration costs 3.22 times as much CPU. All 66 ordinary cases and the intentional zero-booking refusal are retained. This solves a fixed-geometry linear manufactured problem, not the real Gate current error; production defaults remain unchanged.

## Physics

Sound conservation, state-transfer and rainfall-cadence fixes should remain even without immediate score gains, but they do not substitute for omitted water, storage, vertical exchange, phase behavior or representative measurements. The strongest route to improvement is to constrain those mechanisms with observations and preserve exact interfaces. River wave speed, material residence time, surface drift and ecological response require distinct validation.

## Prediction

Local improvements are demonstrated within their actual supports. Broad superiority to operational source models, operational fourteen-day salinity/flow skill and offshore spill-return probabilities are not. Current certainty display curves cannot quantify the chance of being right, even at six hours. A useful next result must beat matched strong controls across independently selected events and disclose availability, uncertainty width and local harms.

## Decision

Prioritize Sacramento water/storage attribution; isolate Delta forcing, numerical and initialization errors; then validate Bay profiles and near-inlet transport/return. Keep a permanent issued contest running in parallel with frozen source-model and baseline inputs. Score by event, season, station, depth and lead, adding ensemble reliability and sharpness when coherent members exist. Preserve the existing visualization and agreed optional flow-marker design; do not present display weights, habitat proxies or exploratory day-14 paths as calibrated probabilities.

## Limitations

This is a completed evidence assessment, not completion of the underlying scientific problems. Existing numeric results are from multiple versions and must not be pooled into a single current-model score.

The historical simple baselines in the December 4 contest use revised observations. Actual availability is not certified for those baseline rows; newly captured competitor inputs remain separate. Repeated station/issue pairs do not count as independent events.

Old geometry and uncertain operations persist. Some river windows have severe gaps, and through-route dates selected using Verona cannot independently validate upper timing. The March winter control overlaps another event.

Raw-model profile and historical radar checks are not final corrected issued forecasts. Matching a field to a surface measurement or removing a datum bias changes the question being tested.

NOAA criteria depend on version and purpose as well as variable and support. The 2003 tidal-region navigation standard legitimately uses 7.7 C, derived from density and vessel-draft requirements; the 2020 Cook Inlet assessment uses 3 C. Both dated references are now separately labeled in the active benchmark and regenerated validation documents. Neither is a universal RMSE or ecology/spill pass mark, and no universal supersession is established. Model settings, historical scores and frozen snapshots remain unchanged.

Current evidence does not establish fish abundance/activity, oxygen stress, sediment exposure, sediment-bound Bay transport or ecological response. These need their own state variables, observations and independent tests.

## Reproduction

Follow the linked by-type report for exact score supports, comparisons and experiment-specific reproduction commands. This assessment requires only reading retained evidence; no model runtime or heavy compute was used.

Follow the Bay/offshore and interface reports for source horizons, source-model warnings, field transformations and distinctions between discharge correction, constituent conservation and parcel handoff. Official source links are embedded there and in the by-type report.

The flow-marker design document records the separately agreed visualization direction. It is a design specification, not an implemented improvement or additional validation result.

## Record history

- 2026-12-04 · Retrospective whole-system assessment requested by the user. Synthesized already retained results, preserving original calibration/holdout classifications and separating numerical fixes from environmental and forecast skill. No new experiment, source adjustment, UI change or deployment.
- 2026-12-04 · Included completed Martinez outcomes after 27,428 independent arithmetic checks, including budgets and regional panels. Linked the separate interface audit and agreed visualization design for public notebook readers.
- 2026-12-04 · Added completed Emmaton diagnostic after 571,520 independent numerical checks. Endpoint sampling changes reported error without changing state; finer steps/grid do not repair the oscillation. Original gate failures and their explicit accounting explanation remain visible. No production improvement or independent-event forecast claim.
- 2026-12-04 · Primary-source review corrected the initial interpretation of NOAA temperature tolerances: 7.7 C is valid in the 2003 navigation standard, while the 2020 Cook Inlet assessment uses 3 C. Retained both dated references rather than claiming the older value was erroneous or universally superseded.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.
- 2026-12-06 · Pinned the already-published Columbia supporting document to its exact pre-repair bytes before updating current map coverage guidance; prior findings and evidence content are unchanged.
- 2026-12-06 · Appended the overnight numerical transport/hydraulic work and frozen observation arrivals without rewriting the original December 4 experiment results. Updated the summary to direct readers to the dated follow-up. Deployment identity remains in official release receipts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/20261204-model-quality-by-type.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/20261204-model-quality-by-type.json)
