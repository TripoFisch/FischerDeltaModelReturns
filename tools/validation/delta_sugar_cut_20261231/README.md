# Sugar Cut flow and conductivity at Golden Anchor

**Sturgeon and DSM2 tied on discharge at all four qualifying starts.** The signed flow error reversed between sparse summer records and autumn. The summer gauge missed too many readings to justify a larger assumed withdrawal.

## Why this spot matters

The [DWR station metadata](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=SGA) place SGA in a bend just outside the two branches. The [DWR circulation study](https://www.resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Final-Report/Attachment_3_MSSModelingAssumptionsDraft_ADA.pdf#page=42) describes the negative flow direction toward the slough. Channel 183 points north from node 149 to 58. Channels 194 and 820 supply the upstream junction. The gate is on one branch. The aerial views and two independent field geometries put SGA on the common entrance, 19.96 m southwest of the modeled line and about 189 m in plan from the junction. The nearest point is 203.46 m along the modeled reach.

At a fixed +0.5 m NAVD88, the marker lies about 3 m inside one connected span, 54 m on the [10 m Delta grid](https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/d10040a8-4880-4f0e-90e7-86f57556bd9d/download/dem_delta_10m_20250312.zip) and 50.5 m on the 2 m South Delta topographic and bathymetric grid. These are static checks. The actual stage varies. [Location receipt](crossing.json) includes the coordinate, both network and terrain digests, download links, corresponding 2022 NAIP and USGS image bounds and the results at 0, 0.5 and 1 m.

## Same point and times

Each cell below shows a mean of individual start-period root mean square errors. All fields use the exact same successful readings for each head-to-head pair. Each period casts one vote. A 5% difference is a practical comparison band. It does not establish a confidence interval.

| Observation set | Starts | Readings | Sturgeon | DSM2 | Hold latest |
| --- | ---: | ---: | ---: | ---: | ---: |
| CDEC flow (ft³/s) | 4 | 4,449 | 137.203 | 137.216 | 229.520 |
| Reviewed DWR flow (ft³/s) | 2 | 2,237 | 124.360 | 124.369 | 200.515 |
| CDEC velocity (ft/s) | 4 | 4,449 | 0.1380 | 0.1380 | 0.2016 |
| CDEC conductivity (µS/cm) | 6 | 7,936 | 142.06 | N/A | 181.20 |

The second line uses the same local gauge and a separately curated data source. It cannot be added to the first line to claim more independent comparisons. The flow and velocity sensors are related. In the CDEC flow test the strict RMS wins split three to Sturgeon and one to DSM2, all too small to clear the comparison band. Both models beat persistence on all four qualifying starts. Of 4,440 observations outside a ±5 ft³/s slack band, Sturgeon placed 3,718 beyond the band in the correct direction, 56 within the band and 666 beyond the band in the opposite direction.

| Start in 2026 | CDEC readings | Hours covered | Signed Sturgeon flow bias (ft³/s) | Sturgeon RMS (ft³/s) | DSM2 RMS (ft³/s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aug 19, sparse | 677 | 217/336 | +17.31 | 70.02 | 70.02 |
| Sep 3, sparse | 402 | 141/336 | +23.07 | 69.89 | 69.88 |
| Oct 3 | 877 | 277/336 | −72.26 | 99.49 | 99.52 |
| Oct 18 | 1,180 | 328/336 | −53.87 | 99.65 | 99.68 |
| Nov 2 | 1,316 | 336/336 | −18.86 | 148.24 | 148.22 |
| Nov 19 | 1,076 | 301/332 | −82.04 | 201.43 | 201.44 |

The sparse rows are excluded from every headline flow score. An hour counts with at least one accepted target in its four quarter hours. At least 80% of target hours and 24 pairs are required. In August and September the gauge missed readings preferentially during lower water. Interpreting those measured means as the full irrigation demand would be unsafe. The sign of the autumn bias persisted at both reach ends, on hourly sampling and after removing the highest-error reading. The two November periods have much lower error when testing an estimate one hour earlier. This diagnostic suggests a phase error. No time shift was applied to a headline result. Check the phase against a continuous independent stage record before investigating a hydraulic change.

Over all six periods the channel-average salt estimate beat holding the latest reading five times. The projected cell and the neighboring first cell had mean errors of 150.50 and 157.46 µS/cm respectively. The approach water therefore has real errors but performs better than the [terminal region](../delta_terminal_sources_20261231/README.md). No contemporaneous raw QUAL salt trace was established at SGA.

## Evidence and boundaries

* The six Sturgeon histories use Sturgeon's own water under historic observed boundaries, originally prepared by [warm.py](../bay_tidal_flux_20261228/warm.py), [make_fields.py](../bay_fork_pressure_20261228/make_fields.py) and [additional.py](../bay_franks_20261228/additional.py). Their transport restarts span approximately seven prior days. The [locked estimates](entrance-lock.json) were saved before [48 raw CDEC responses](retrieval.json) were obtained.
* A separately registered DWR comparison was added after checking CDEC coverage but before computing scores. [DSM2 HYDRO v8.5.1](hydro-lock.json) ran on the corresponding materialized historical model packages, 53 files each. Their digests, coordinate directions, channel length, original hydro time axis and SI conversion were verified. The two simulations have different initial histories. They share the input package and historical target dates. Conditional historical replay cannot prove operational forecast skill.
* The primary estimate uses the last five-minute step ending at each target. Flow interpolates both end rates to a geometrically fixed 17.195% of the channel length. No rating curve or time shift was fitted. A three-step mean scored 133.14 ft³/s for Sturgeon, compared with 137.20 for the registered step. We kept the registered step. Section velocity comes from discharge divided by finite-volume area. Neither model predicts the instrument's particular acoustic footprint.
* CDEC JSON uses fixed Pacific standard labels. The CSV service uses civil labels, including daylight saving time. Unresolved repeated times, any flag, non-finite values, conflicting duplicates, missing sentinels and 48 consecutive equal values were withheld. JSON and CSV had no numerical conflicts on supported records. Persistence requires an existing unflagged reading no more than six hours before the issue. Consecutive 25-hour blocks separate the mean residual from the faster fluctuations.
* The [Water Data Library](https://wdl.water.ca.gov/StationDetails.aspx?Station=B95415Q) lists the identical coordinate at station B95415Q. [DWR's public download table](https://data.cnra.ca.gov/dataset/fcba3a88-a359-4a71-a58c-6b0ff8fdc53f/resource/cdb5dd35-c344-4969-8ab2-d0e2d6c00821/download/station-trace-download-links.csv) supplies the raw time series and quality legends. Retain only codes 1 and 2. Reject 25, 70, 151, 170 and 255. For the [fixed Pacific clock](https://albers.cnr.berkeley.edu/data/ucb/calflod-3d/CEC-500-2017-008.pdf#page=116), independently compare measured WDL and CDEC stages first. Each case showed median disagreement of 0.05 ft, lower than at both one-hour offsets. Sturgeon's frozen transport archive lacks local stage, so no paired stage score appears here.
* [Scores](scores.json), [coverage and quality](coverage.json) and [all per-start checks](paired.csv) include hourly, clock-offset, single-reading, sign and flow-location sensitivities. The library's newest nominal catalog date exceeds the final valid timestamp in the retrieved flow file. It had no discharge at the November 19 start. Do not infer discharge from velocity to fill this gap.

## Repeat the checks

Run `python tools/validation/delta_sugar_cut_20261231/audit.py` with the standard library. It checks the public summaries and receipts. With the project environment and survey libraries installed, `checks.py` exercises clock ambiguity, signed interpolation, data quality and coverage gates.

To reproduce historical figures use the preserved raw sources and six trusted archives. Re-score using `PYTHONPATH=python python tools/validation/delta_sugar_cut_20261231/versus.py "$frozen" "$fresh_output"`. The private frozen folder contains sealed, hydro, observations and wdl folders. Do not replace held files or reuse old digests for updated public sources. To start a separate experiment use a fresh checkout and new records. The following scripts document each stage. Store each generated JSON receipt in that study folder before using the next stage.

| Script | Positional arguments |
| --- | --- |
| crossing.py | native cycle, 10 m DEM archive, earlier 2 m survey directories, output |
| entrance.py | six historic cases, sealed output |
| capture.py | saved entrance lock, new CDEC folder |
| hydro_pair.py | materialized DWR package parent, six historic cases, sealed output, new comparison folder |
| library.py | new WDL folder |
| versus.py | private study parent, new score folder |
