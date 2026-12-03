# Hourly radar rain and Dry Creek runoff

An hourly radar rain estimate increased the curve-number model's runoff
RMSE in both November–December 2026 Dry Creek comparisons. The earlier
window had incomplete flow observations and its hourly radar variant
improved mean absolute error while increasing peak and RMSE errors.
These results support keeping Stage IV as the operational rain input and
using MRMS for opt-in validation.

## Comparison

The experiment used Dry Creek near Galt, USGS 11329500, in the 843 km²
virtual catchment that enters the Mokelumne. Every variant used the
configured average curve number of 77, the same unit hydrograph and
ten days of Stage IV rain to initialize runoff. Within each evaluation
window the variants used Stage IV daily totals spread across each
noon-to-noon period, MRMS totals spread the same way, or the native
hourly MRMS totals. The two MRMS runs had exactly the same daily rain
depths. Estimates were compared with hourly gauge means from at least
three readings, above a baseline of the median observed flow in the
antecedent 24 hours. All variants used the same observed hours. The
reconstruction exercises the curve-number fallback in isolation from the
National Water Model and RFC inflows. [NOAA MRMS product definitions](https://www.nssl.noaa.gov/projects/mrms/operational/tables.php) · [USGS 11329500](https://waterdata.usgs.gov/monitoring-location/USGS-11329500/)

| UTC interval, noon to noon | Observed hours | Forcing | Rain (mm) | RMSE (m³/s) | MAE (m³/s) | Paired volume (million m³) |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Nov 18–23 | 75/120 | Gauge | | | | 0.376 |
| | | Stage IV daily | 66.200 | 63.15 | 44.59 | 12.240 |
| | | MRMS daily | 70.053 | 63.94 | 46.37 | 12.852 |
| | | MRMS hourly | 70.053 | 67.26 | 34.20 | 9.229 |
| Nov 29–Dec 3 | 96/96 | Gauge | | | | 0.020 |
| | | Stage IV daily | 23.123 | 3.08 | 1.81 | 0.635 |
| | | MRMS daily | 23.915 | 3.27 | 2.17 | 0.761 |
| | | MRMS hourly | 23.915 | 4.59 | 2.23 | 0.761 |

The first interval lost 45 gauge hours, including part of the storm onset.
Its volumes and maxima describe the paired hours. The hourly MRMS modeled
maximum there was 193.57 m³/s, compared with 112.20 m³/s for Stage IV and
2.89 m³/s observed on the paired hours. In the fully observed second
window the hourly variant's peak was 14.13 m³/s against 0.21 m³/s observed,
and its paired volume was about 39 times the gauge volume. Changing the
timing of the measured rain did not resolve the excessive modeled response.

All 216 MRMS hours had valid precipitation in all 941 selected catchment
cells, including verified zeros. Missing or out-of-coverage cells are
screened at ingest. The experiment requires at least 80% valid area-cell
coverage for each rain interval in both sources. The archive's modification
timestamps lagged the native hour ends by 56 minutes 2 seconds to 57
minutes 35 seconds. The input cutoff uses the later of the documented
60-minute nominal latency and the recorded archive timestamp. Acquisition
and archive modification times are saved separately. The run uses later
retrieved grids and provisional discharge for retrospective evaluation
and provides no issued-forecast skill estimate. [November 30 MRMS archive](https://mtarchive.geol.iastate.edu/2026/11/30/mrms/ncep/MultiSensor_QPE_01H_Pass2/)

## Other input checks

| Candidate | Availability observed | Decision |
| --- | --- | --- |
| SMAP L4 | Earthdata returned a Dry Creek antecedent sample at Nov 27 10:30 UTC. Root-zone moisture was 0.230 m³/m³ and root-zone percentile was 84.2. Already stored regional samples from the second window had fetch timestamps roughly 52–83 hours after their nominal time. | Use for further evaluation of antecedent state once original availability is recorded. The previous held-out percentile-to-curve-number mapping increased median relative error from 62% to 70%. [SMAP L4 v8](https://nsidc.org/data/spl4smgp/versions/8) · [Held-out runoff results](../../tools/validation/virtual_gauges/results.md) |
| SNODAS | The direct Dry Creek sample at Nov 30 06:00 UTC supplied 0 mm of snow water equivalent and 0 mm of melt. All 143 regional snowpack samples in these windows also had a value of zero. | Neutral for the sampled rain events. A snowmelt comparison needs events with measurable snowpack and boundaries that account for melt already represented by river models. [SNODAS](https://nsidc.org/data/g02158/versions/1) |
| OPERA DSWx-S1 | The catchment-box catalogue returned four acquisitions in each window. The latest processing timestamps for those tiles were 6.2–17.5 hours after acquisition, and the regional cache contained working classified tiles. | Available for delayed inundation checks. Its effect on runoff estimation remains unresolved. [OPERA DSWx-S1](https://podaac.jpl.nasa.gov/dataset/OPERA_L3_DSWX-S1_V1) |
| ECOSTRESS | Three acquisition times intersected the first catchment window, and none intersected the second. The regional store held 37 quality-screened land readings from the first period and none from the second. | Useful only on supported overpasses. Its impact on runoff remains unresolved. [ECOSTRESS L2T v003](https://data.nasa.gov/dataset/ecostress-tiled-land-surface-temperature-and-emissivity-instantaneous-l2-global-70-m-v003) |

Regional fetch timestamps show when the tested store wrote the samples.
They can include backfills and revisions. The land and satellite checks
use existing adapters and caches without adding their values to river
boundaries that already reflect rainfall or snowmelt.

## Reproduce

Use the project's Python environment with `fdmr_py` and the optional
`eccodes` bindings. Supply the NOAA Stage IV archives spanning ten days
before the evaluation window through its end and a complete archived USGS
continuous-discharge JSON response covering the event and the prior day.
`--download` adds missing MRMS hours to the supplied scratch cache.

```sh
python tools/validation/virtual_gauges/rain_ablation.py \
  --region regions/sf-bay-delta --catchment dry-creek-mokelumne \
  --start 2026-11-18T12:00:00Z --end 2026-11-23T12:00:00Z \
  --stage-iv scratch/stage-iv --mrms scratch/mrms \
  --usgs scratch/dry-creek-usgs-20261101-20261203.json \
  --out scratch/dry-creek-nov18.json --download
```

For the second run use `2026-11-29T12:00:00Z` and
`2026-12-03T12:00:00Z`. The report records paired-hour flows, spatial
coverage, timestamps and archive digests. The run writes only the chosen
scratch cache and result file.
