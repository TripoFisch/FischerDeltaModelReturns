# Does a single operational pressure forecast improve the tide?

We locked each atmospheric forecast with its earlier tide, water level
and pressure observations before requesting any later measurements.
All 12 original operational cycles met the source tests. Of 72 possible
station-starts, 57 had the required gauge inputs.

Martinez supplied nine starts. July 2025 lacked sufficient level support.
November lacked the cutoff pressure and December lacked prior pressure
coverage. Seattle supplied no usable cutoff pressure. Port Chicago,
Richmond, San Francisco and Toke Point each supplied 12 starts. We did
not borrow a nearby gauge to fill gaps or choose replacement dates.
The nearest gridded pressure location to the Martinez reference was
10.07 km away.

The [historical forecast receipt](panel-lock.json) was sealed at
08:41:10 UTC on 31 December 2026 with digest
`c117c6f388d4a85930c7ccb38f8173f1a777f40cfc090652efa10820853007ea`.
These modeled controls were generated after each event. The pressure
source had to be an original forecast from the same day, with all 79
samples in its single 00 UTC cycle available by the noon cutoff.
The separately registered [31 December issue](../delta_native_pressure_issue_20261231/README.md)
requires all of its station evidence before the actual forecast lock.

## What changed and what still failed

**Keep the current model.** The direct adjustment lowered average
14-day error at all four Bay sites, but four of eight Martinez starts
got worse. There were too few complete starts, and both treatments
made the overall error larger at Toke Point.

Errors below are the mean of the supported forecasts' root mean square
water-level errors in centimetres. Every column uses the same readings
within a row. Lower is better. The count of better starts compares the
direct response to the original tide forecast. See [all paired station
results and rejection checks](panel-screen.json).

| Gauge | Complete starts | Original tide | Direct response | Delayed response | Better starts, direct |
|---|---:|---:|---:|---:|---:|
| Martinez | 8 | 11.07 | 10.46 | 10.41 | 4 |
| Port Chicago | 12 | 9.75 | 8.93 | 8.87 | 6 |
| Richmond | 12 | 7.54 | 7.04 | 6.97 | 7 |
| San Francisco | 12 | 6.54 | 5.80 | 5.72 | 8 |
| Toke Point | 12 | 13.64 | 13.95 | 13.93 | 5 |
| Seattle | 0 | unavailable | unavailable | unavailable | unavailable |

Martinez qualified on eight complete starts and eight first days.
The minimum was nine for each. June 2025 had 240 of 336 represented
hours over fourteen days and 18 of 24 on day one. Its first week
qualified separately. We kept 611 Martinez readings across the
eight qualifying full starts, representing 2,625 hours.
Both pressure treatments won on exactly half of these starts.
The direct adjustment made four starts more than five percent worse.
The delayed adjustment did that on three.

| Martinez window | Starts | Original tide | Direct response | Delayed response |
|---|---:|---:|---:|---:|
| First 24 hours | 8 | 9.71 | 9.66 | 9.68 |
| First week | 9 | 11.07 | 9.99 | 9.91 |
| Second week | 8 | 10.26 | 10.29 | 10.27 |
| Full horizon on six-hour ticks | 8 | 11.05 | 10.44 | 10.39 |

The direct treatment helped six of nine first weeks but only two of
eight second weeks. The largest full-window deterioration at Martinez
was 0.63 cm in January 2025. April remained poor at 29.69 cm even after
improving from 31.49 cm. The pressure term cannot account for that miss.

### Timing, amplitude and weather

The principal lunar semidiurnal tide at Martinez barely changed. The
mean absolute timing error went from 8.26 to 8.18 minutes with the direct
treatment. Mean absolute amplitude error went from 1.93 to 1.92 cm.
Average absolute bias fell from 5.59 to 4.69 cm. Centred error fell
from 9.02 to 8.76 cm. The larger effect was on the background level.

One Martinez forecast met the rapid pressure-change threshold. In
March 2025, its stage error fell from 13.20 to 9.76 cm. On the other
seven starts it changed from 10.76 to 10.56 cm. Actual pressure moved
rapidly on two starts. Their average stage error fell from 11.03 to
9.24 cm. The six quieter observed cases went from 11.08 to 10.87 cm.
The forecast missed the December 2024 rapid change. One forecast
event cannot establish a storm response.

Toke Point's direct response gave a smaller centred error, from 11.36
to 10.63 cm, and a larger average absolute bias, from 5.98 to 8.44 cm.
Its rapid and quieter forecast groups both had larger overall error.
The March test worsened by 4.44 cm. The mean pressure forecast RMS
was 5.39 hPa there and 2.81 hPa at Martinez. A future trial should
separate the slowly changing coastal pressure reference from the
short response and evaluate both weeks independently on new dates.

All 25 fallback checks preserved the original values. Six invalid
catalogue cases were rejected. The guard has no permission to issue
from missing station inputs, earlier historical files received after
their cutoff or pressure messages from a different initialization.
No result compares Sturgeon against a different water model.

## How the comparison works

For each fixed noon start, we test the same tide prediction and two
possible pressure responses. Use the observed pressure average from the
earlier seven days. For each original pressure value, a rise of ten hPa
predicts a level decline of 9.95 cm at equilibrium. Subtract the initial
response with the same 24-hour taper as the tide fit to keep the measured
starting level. The secondary arm relaxes toward each new pressure value
with a six-hour time scale. No forecast pressure is filled between records.
Never use this sparse history to suggest the full production solver was run.

The 00 UTC run supplies the starting pressure at lead 12. It then yields
44 three-hour and 34 six-hour verified opportunities. The full 78 future
times represent 336 hours. The uniform sensitivity uses 56 six-hour times.
The later six-hour sampling alone cannot resolve both components of the
12-hour solar tide. The harmonic test therefore uses the mixed clock and
one shared valid mask across all methods. It estimates a mean, trend, M2,
S2, K1 and O1. Timing is relative to measured peaks. Positive is late.

The comparison pairs errors within the exact same station, start and
observed instant. Use duration-weighted RMS in each interval and an equal
weight for each supported launch in a station summary. Require 80 percent
of elapsed hours with at least 24 observations, or six observations for
the first day. Keep the day-one and week comparisons distinct. A pressure
movement is rapid if at least one complete 24-hour change in the first
72 hours reaches 8 hPa. Observed groups require every pressure sample in
that period. That classification is diagnostic and never switches forecasts.

Only historical station inputs with timestamps no later than the selected
cutoff can form the forecast. NOAA companion levels may use adjacent
six-minute lookback readings to fit a quarter-hour control. Missing or
invalid neighbors stay missing. Only raw observations enter the pressure
mean and later comparison. All historical station files were obtained
after the fact. The later receipts cannot pass the live issuance guard.

## Sources and clocks

The [ECMWF open data catalogue](https://www.ecmwf.int/en/forecasts/datasets/open-data)
identifies the atmospheric forecast. ECMWF real-time forecasts accessed on
31 December 2026 through the [AWS registry](https://registry.opendata.aws/ecmwf-forecasts/)
and [dataset DOI](https://doi.org/10.21957/open-data).
Source © ECMWF under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
We extracted sea-level pressure, converted Pa to hPa, sampled the nearest
cells, and derived water-level changes and paired errors. The archive can
change. An object date is evidence of availability, distinct from the time
a forecast was obtained locally.

[NOAA CO-OPS](https://api.tidesandcurrents.noaa.gov/api/prod/) provides
astronomical tides, local air pressure and companion water-level observations.
The [California Data Exchange Center](https://cdec.water.ca.gov/) provides
Martinez MRZ water level from sensor 1. A matching time and value in the
event CSV and JSON are two checks on the same record. They represent one
measurement. The station-specific fitted offset bridges local vertical
references. Only the Martinez trial keeps the historical stage floor.

## Reproduce without moving the issue

Use the archived runner and [earlier tide study environment](../delta_pressure_tide_20261231/README.md),
plus rasterio with GRIB reading support. Keep GDAL and numerical libraries
single-threaded. A separate WORK directory retains the catalogue records,
station files and private forecasts. Do not replace a sealed issue.

* `python pressure_messages.py WORK/raw DATES` retrieves only catalogue
  entries and selected pressure byte ranges. DATES are the fixed dates
  in [the reader](pressure_messages.py), in YYYYMMDD form. Process one
  day at a time and resume missing records only. The private source
  contains receipt times. Check the native file and message SHA values.
* `python panel_files.py WORK DATES` obtains the earlier lookbacks.
  `python test_pressure.py` checks the hydrostatic limit, physical sign,
  datum invariance, stale and missing inputs and release-clock behavior.
* `python freeze_panel.py WORK WORK/sealed` locks the earliest inputs,
  forecast array hashes and the 79 native times including the cutoff.
  Keep the original [receipt](panel-lock.json) from this experiment.
  Obtain the expected digest separately from the saved issue receipt.
* `python clock_panel_receipt.py WORK DIGEST DATES` validates all
  forecasts against that external digest and then retrieves later
  observations for supported sites only. The private run restricted
  all writes in this step to WORK/targets. Never call it before the lock.
* `python clock_panel_receipt.py WORK DIGEST --score` produces the
  [comparisons and gates](panel-screen.json) using the same native-time
  score functions. A newly downloaded archive may have revisions or
  different receipt times. Preserve those results as a new experiment.

Files on the ECMWF public AWS mirror were intermittently unavailable.
For each of the four dates spanning mirrors we verified one identical
raw pressure message and all six decoded values against the [Google
public mirror listed by ECMWF](https://github.com/ecmwf/ecmwf-opendata/blob/main/ecmwf/opendata/urls.py).
The remaining messages come from that same original operational cycle
on the Google public mirror. Subsequent collection used serial requests
and back-off. No other model, issue or interpolated source was used.
