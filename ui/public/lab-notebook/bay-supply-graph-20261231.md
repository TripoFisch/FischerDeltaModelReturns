# Does the shape of the water improve a missing salt or heat estimate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-supply-graph-20261231.html) · Forecast verification · 2026-12-31 · completed

Using connected water paths to spread the measured salt level cut average error sharply. That approach still lost at four gauges, including China Camp. For temperature it worked better to spread the source error.

## Question

Is the depth and connectivity of each Bay path a better guide to the salt supply than its length alone?

## Method

Withhold each station in turn and all check-only stations at all times. Evaluate the 13 complete Pacific standard days starting December 17 using the 01:15 UTC December 31 cycle, its raw source fields, the frozen station store and the ordinary 18-hour daily coverage rule. Accept stations within the configured water-mesh radius. Use the actual Bay geometry, source units and daily salinity conversion. First check that the reconstructed published correction errors agree with the archived station diagnostics. Do not call a contemporaneous station interpolation a forecast.

Compare raw values, the existing water-path inverse-square correction and direct measurement interpolation. Replace inverse-distance weights with the connected graph solution for unit depth, harmonic face depth and harmonic depth to the five-thirds power. Weight each triangle edge by its equal tributary area divided by squared length, then apply the depth factor. The five-thirds factor is a sensitivity to depth, not a calibrated velocity. Test interpolation of both source residuals and the observations directly. Use only the connected component of the donors and withhold any unsupported station.

Require a bounded, constant-preserving solution and small interior balance error. Compare equal-station mean squared errors, the independent check-only gauges, the first six versus last seven days and worst site losses. Require improvements overall and on both time blocks and no site worsening by more than 5% before testing as a regional adjustment. Separate temperature from salt.

Before evaluating any spatial trial, retain the failed audit and exclude every independent check that cannot reproduce its original count and diagnostics. Stop if any donor fails. Apply this rule to every candidate, including raw and operational values. No attempt to fit a receipt cutoff or to remove a difficult station on the basis of its model errors.

## Measured

Stations, held-out station-days, RMSE, bias, water-only connectivity, bounds and balance of the interpolation weights.

## Results

For salinity we scored 179 station-days at 14 sites. Equal-station RMS error was 10.356 psu in the raw source, 4.583 for the existing correction and 3.047 when interpolating observations directly with the same distance weights. Direct interpolation on the depth-weighted mesh reduced it to 1.627 psu, improving 10 stations. The early and late errors were 1.665 and 1.595 psu versus 5.041 and 4.150.

Holding Collinsville out, the source missed by 2.252 psu and the ordinary correction missed by 13.405. The direct depth graph missed by 1.477. At Antioch the same method moved from 1.550 to 2.584. At China Camp, the only qualifying independent salt check, it moved from 2.501 to 3.434. None of the six mesh methods passed the station guard.

Temperature covered 244 station-days at 19 sites. Spreading source errors with the five-thirds depth rule reduced RMS error from 0.489 to 0.406 °C. It improved 13 sites and reduced independent error from 0.580 to 0.457 °C at six checks. Five sites worsened by over 5%. Direct interpolation missed by at least 0.898 °C.

Both fields reproduced the archived station counts and errors within tolerance except at one excluded check, Pier 15. Its extra day and its shared mesh point are recorded in the audit. All five synthetic controls passed.

## Physics

The graph connects stations through water and preserves a constant concentration. The raw salt gradient at Collinsville was more reliable than the error transferred there from neighboring sites. The steady graph does not resolve the shoreward lag at China Camp.

## Prediction

The comparison uses same-day readings elsewhere. It measures spatial reconstruction before clipping and hourly interpolation. It gives no estimate of 14-day forecast skill.

## Decision

Retain the existing operating method. Test the source gradient separately from the measured signal using frozen earlier forecasts. Require regional and station-level skill before changing the Bay fields.

## Limitations

The graph is a steady interpolation test. It does not integrate tides or conserve salt across time. A source gradient can be wrong for reasons other than geometry.

## Reproduction

From the study directory run supply.py with the frozen 20261231T0115Z cycle directory, the accompanying station SQLite snapshot and a new output path, using the repository Python packages. Run pytest on test_graph.py. The published summaries contain station errors only.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · The initial reproduction check stopped both comparisons before evaluating alternatives. Pier 15 has 13 days in the later store versus 12 in the original analysis. Only six of 22 salinity readings for December 29 have receipt timestamps no later than 01:15 UTC on December 31. The source analysis itself is dated 00:00 UTC. Last-write times cannot recover the exact original station snapshot.
- 2026-12-31 · The first graph factorization stopped because the excluded Pier 15 check and USGS 374811122235001 both use vertex 1023. Remove unqualified checks before forming the graph. Duplicate qualified anchors remain a hard error.
- 2026-12-31 · Completed the registered comparisons. Both salinity and temperature had site regressions despite regional gains. No change to the live analysis.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-supply-graph-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-supply-graph-20261231.json)
