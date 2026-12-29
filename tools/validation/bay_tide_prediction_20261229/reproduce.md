# Reproducing the current forecasts

These tests reconstruct what could be calculated using earlier observations. We do not have the original times each observation was received or revised. The estimates here use no future velocity or water-level input. The common dates, error definitions and the records not used appear in the attached files.

## Data and setup

Follow the [instrument study](../bay_bed_observed_20261229/reproduce.md) through the public download and checksum checks. This study uses its verified USGS current archive, four NOAA instruments, checked clock and layer functions, and the earlier lunar projection. The [USGS release](https://doi.org/10.5066/P14QSDXY) uses a fixed UTC−8 clock and positive seaward velocities. We change to UTC and positive inland. The [NOAA service](https://api.tidesandcurrents.noaa.gov/api/prod/) supplies metric data in GMT. See the [additional requests and receipts](new-profiles.json) for exact dates. No NOAA amplitudes or predictions enter a fit.

Use the same Python environment as the companion study. Set ST to its bed-observed folder and preserve its out and raw subdirectories. Place this study's four scripts in a new empty folder. Work there with one numeric library thread. Run in this order.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$ST/out:$PYTHONPATH"
python -B fortnight.py
python -B new_profiles.py
python -B transfer.py
python -B opposed.py
sha256sum -c projection.sha256
```

The separate numerical rerun uses the same saved responses. The checksums are of the actual bytes, including the fitted prediction arrays. Agency revisions, serialization and numerical library changes may affect the digests. The CSVs are sufficient to recompute the aggregates without reading raw observations.

## Windows and methods

* Each USGS issue falls at 00 UTC on the fifteenth. The data selection uses the preceding 28 days. Of 51 site-months, six had a previous final check, six would borrow those weeks to train, seven lack prior profiles, and five failed the 80% coverage requirement. The 27 cases cover 13 issue dates. We preserve 2023 outside this comparison. See the [inventory](coverage.csv).
* The longest contiguous group of at least five reliable bins is selected on the history alone. At each time a selected bin must lie below 85% of measured water depth above the instrument and have plausible speed components. The two velocities are equal-thickness halves of the usable column. If the number of bins is odd the middle one is divided equally. These point profiles need not describe total flow across the whole channel.
* The NOAA runs retain all but the most surface-exposed bin. We kept the actual clock offsets and preserved incomplete rows as missing values. Each forecast begins after 28 days. The Hudson issue is September 29, 2019 and the Bay issue August 27, 2013. The first two target days of that Bay test also appeared in the preceding instrument study. Only the Hudson target window was wholly new among these four. Stress tests drop one additional bin at both boundaries, change heading by ten degrees either way, or end the fit a day early. The last sample in the stress with a delay is also a day older.
* The five-frequency baseline uses M2, S2, K1, O1 and M4. The ellipse fit adds N2. The lunar fit adds both N2 and Q1. The compound fit adds MN4 and MS4 as well. Every sine and cosine amplitude and the constant are fitted separately in each layer using finite paired data. Numbers in method names are history days. The forecast length stays at 14 days. Holding repeats the final scheduled pair if both samples exist. One USGS period lacks that pair.
* Root mean square error in m/s covers both layers at common times. Average the station-period scores equally. Calculate lead-day scores where at least 80% of the day is observed and preserve missing week scores. The primary uncertainty interval uses 5,000 draws of 13 issue months with replacement, keeping the stations within a date together. It describes the empirical issue variation. Adjacent fits share history, so it is not a claim of independent samples.
* Both layers must show a stable reversal in the same direction around the reversal of the observed column mean. The earlier event matcher checks a 2 cm/s strength threshold, unique correspondence within 90 minutes and continuous support. For each eligible measured event, either average the two absolute timing errors or charge 90 minutes for an unmatched event. The joint columns additionally restrict both forecasts to the same matched events. Counts of simultaneous opposite directions are individual readings at least 2 cm/s in each layer. Retain separate summaries at six and fifteen minutes. Do not treat a run of readings as independent events.
* The last experiment keeps the longer lunar forecast of the column mean exactly fixed. Its velocity response uses earlier speed, acceleration and a constant. Its memory alternative uses the prior hour with 30-minute exponential weighting, substituting predicted means after launch. Major uses M2, S2, K1 and O1 plus a constant for layer difference. Common keeps the smallest shear when all estimates agree on sign and zero otherwise. A reduction in both detected and falsely identified countercurrents can mean a less sensitive detector. We require both to be reported.

No station amplitude was transferred from one instrument to another. No change was made to the model, the current display or an issued forecast.
