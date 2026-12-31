# Separating an incoming tide error from operations and propagation

The November 19 archived case had too much water level entering the Delta. Providing the *later measurements* at Martinez lowered mean stage RMS error across six southern gauges from 1.041 to 0.748 ft. The principal lunar semidiurnal wave still reached Sugar Cut 54 minutes early. That remaining timing problem deserves a local test.

## Incoming level

The [original six hydraulic states](../delta_sugar_phase_20261231/README.md) are the controls. The first five use observed Martinez stage after the nominal start. Across their 6,719 accepted quarter hours the prescribed trace matches the new CDEC measurements to rounding. Those comparisons check data handling and have no independent forecast value.

November 19 is different. It uses an as-of reconstruction forced with CDEC observations up to the origin and NOAA Martinez-Amorco Pier 9415102 astronomical predictions afterward. The source store reports NOAA on MLLW. The Delta runner shifts, scales and offsets the tide relative to the preceding seven days of Martinez river observations. Its fitted motion was about 14 minutes earlier with 1.036 times the amplitude and a 0.695 m offset. This operation combines station, datum and recent water-level differences. Treating the offset as a geodetic conversion would be wrong. Reconstructing this run to within 0.000001 ft verifies the input recipe. The stored receipts for **both** series postdate the issue. This is retrospective evidence.

The archived forcing record ends at December 3 08:00 UTC, 332 h after the nominal November 19 12:00 UTC start. Among 1,325 valid quarter hours the incoming stage has +0.375 ft bias, 0.482 ft RMS error and a 6.4 minute M2 lead. Both source packages have the same boundary orientation at channel 441 downstream, node 361. The DSS series and HYDRO surface agree to 0.0001 ft or better at every step after HYDRO initializes from an independent level.

## South Delta temporary rock barriers

The [tentative calendar](https://cwc.ca.gov/Home/Programs/State-Water-Project/Operations-and-Maintenance/South-Delta-Temporary-Barriers-Project) and [DWR completion update](https://water.ca.gov/Programs/State-Water-Project/Operations-and-Maintenance/South-Delta-Temporary-Barriers-Project) were checked on December 31. Project pages change. The schedule is planning evidence. DWR confirmed all three removed by November 23. For comparison these are the three tentative dates, then the installation flag's first zero from both input archives. Times in the last column are UTC, on the stated calendar date.

| Structure | Breach | End of work in water | Complete | Archived flag |
|---|---|---|---|---|
| Old River near Tracy | Oct 27 | Nov 17 | Nov 24 | Oct 29 18:15 |
| Grant Line Canal | Nov 4 | Nov 20 | Nov 25 | Nov 2 17:00 |
| Middle River | Nov 18 | Nov 24 | Nov 25 | Nov 20 17:30 |

All three satisfy the confirmed status by November 24 00:00 fixed PST. An exact breach time is unknown. The sensitivity uses only the installation flag in the existing rule, leaving pipe and crest records unchanged. The rule tests after solving a step and acts in the following five-minute step. A first check expected same-step action and failed. Reading the trigger semantics and verifying **every** solver gate setting against the one-step action clock resolved that check. No hydraulic rule was changed.

The two earlier-removal bounds activate where a structure remained installed after the start of the first full day following its planned breach. The first changed input must follow the issue. Grant Line was already open in the archive, so no test reinstalls it. Across the six fixed southern gauges the October 18 case with earlier Tracy removal degraded mean stage RMS from 0.28275 to 0.29092 ft. Earlier Middle River removal changed November 19 from 1.04087 to 1.04002 ft. Neither supports changing public operations.

## Independent evidence and limits

[Martinez](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=MRZ), [Mallard Island](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=MAL) and [Rio Vista](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=RVB) report event sensor 1 elevations in feet. The station histories indicate NAVD88. See [the gauge protocol](../delta_sugar_phase_20261231/README.md) for the two clock formats, flags, ambiguity, flat-run and coverage checks. The two interior points are *DSM2 reference only*. They have 352 and 381 m assignments to the corresponding model channels and serve as broad route checks. Their largest absolute phase errors relative to the incoming error are 1.6 and 6.7 minutes. Do not treat these as new Sturgeon forecasts.

The six fixed southern sites have original Sturgeon and DSM2 results. Phase error is negative for early peaks. Each reported excess phase uses the intersection of the gauge and Martinez valid clocks. The M2 fit at the Tom Paine pump is too weak to interpret. Levels use feet and Sugar Cut flow uses cubic feet per second. The mean across sites averages site RMS errors equally. Within a site every comparison uses the same samples. Directional subsets use a centered difference in measured level with two valid neighbors, omitting zero slopes and gaps. This indicates rising or falling water, which need not be the direction of local discharge.

The November tide bound changes only the prescribed free surface after issue. Interpolate between adjacent valid readings from the issued value and retain 13 unsupported five-minute steps. The later information lowers mean stage RMS from 1.222 to 0.821 ft on rising water and 0.775 to 0.628 ft on falling water. At Sugar Cut, level RMS fell from 0.860 to 0.521 ft and flow RMS from 201.43 to 182.41 cfs. The M2 leads fell from 67.2 to 53.8 and from 82.6 to 69.1 minutes. These individual fits differ slightly from the prior four-way common-clock fits. The sensitivity uses future information and changes forcing relative to DSM2. **No direct win is claimed.**

Every run matches the archived control before its first change across the flow, volume, openings, external flows and floodplain states. The channel continuity residual divided by the earlier channel volume (1 m³ floor) is below 0.000001 over all steps and channels. This checks local continuity, not every component of the full accounting.

## Reproduction

Use the same pinned library, source and trusted private inputs described in the preceding study. Keep the public evidence immutable. The historical compiled solver must load ahead of newer source. These commands assume that Python environment and a fresh private work directory.

1. Run `python timing.py STORE WORK/clocks`. Verify the registered source hashes and raw time-series evidence in [forcing-lock.json](forcing-lock.json). The receipt time changes on reproduction.
2. Run `python incoming.py MAPS WORK` only for a new archive after updating the new study's forcing lock. Evaluation of the recorded study uses the original [tidal-sources.json](tidal-sources.json), saved files and station pages. Never silently substitute revised readings.
3. From independent processes run `python rerun.py STORE INPUTS WORK ARM` for each of `tracy`, `middle` and `tide`.
4. Run `python judge.py STORE SUGAR PHASE WORK RESULTS`. Compare [timing.csv](timing.csv) and [study.json](study.json). The latter includes the gauge clocks, each gate trigger, the limiting observations, the tide transformation and closure checks.

The raw NOAA and CDEC data, binary hydraulic states and original issues stay in private archives. Nothing in this study modifies the operational solver.
