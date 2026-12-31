# Does the shallowest water at China Camp explain most of the temperature error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/china-camp-depth-20261231.html) · Forecast verification · 2026-12-31 · completed

At the China Camp pier, low water accounts for 36% of squared temperature error. The largest difference appears after forecast day two. No measured depth was zero or negative.

## Question

Does a historical warning about low-water exposure explain the current forecast misses at the pier?

## Method

Use the 31 December 00 UTC score archive and join the provisional [ocean record](https://www.ndbc.noaa.gov/data/realtime2/SCQC1.ocean) by exact observation time. Keep original issued scores unchanged. Require the archive and later file to agree on temperature and salinity before conditioning on depth. Report missing, revised and nonpositive depths separately. Use the 25th and 75th percentiles of positive sensor depths among distinct paired times as empirical low and high groups. Quantiles describe the sample, not immersion thresholds. Compare original errors and missed or extra thermal windows by group and rising versus falling water using the reading 30 minutes earlier. Repeat using the earliest matched issue for each observed time and compare days 1–2 and 3–14. Count squared-error share and check whether the shallowest quarter accounts for a majority. Recompute pooled scores excluding nonpositive depths and the lowest quarter only as sensitivities. Never exclude a record from the official score. These are target measurements for diagnosis, unavailable to a forecast at issue.

## Measured

Temperature and salinity RMSE, direction of water movement, missed and extra windows, depth quantiles and squared error.

## Results

All 556 distinct readings matched both published quantities exactly, spanning 2,257 forecasts. NOAA sensor depths ranged from 0.1 to 2.6 m. No record was missing, revised or nonpositive in this comparison.

At or below 1 m, temperature RMSE was 2.085 °C and salt error 3.239 PSU. At 1.8 m or higher, errors were 1.199 °C and 1.322 PSU. The low group supplied 35.6% of squared temperature error, or 41.1% using the earliest forecast for each reading.

Even without this low group the temperature RMSE would be 1.670 °C, versus 1.788 for all pairs. The middle depths alone account for 51.9% of squared error.

During the first two days thermal error was similar at low and high water, 1.103 and 1.128 °C. On days 3–14 it separated to 2.717 and 1.268 °C. On those later low waters the forecast ran 2.240 °C warm on average.

Across all days low rising water gave a larger temperature error than low falling water, 2.191 versus 1.946 °C. Low rising water also had larger salt error, 3.558 versus 2.986 PSU.

## Physics

The low-water contrast depends on forecast horizon. Historical sensor exposure alone cannot explain the pattern. Local mixing, heat storage and the sampling schedule still need separating.

## Prediction

No forecast change tested. Measured depth at the target time is not an available forecast input.

## Decision

Retain all measurements. Compare different forecast ages at the same target times, then estimate local depth from information available at issue.

## Limitations

A depth reading is not a quality flag or a survey of the local bed. The historical station report cannot diagnose a specific December measurement.

## Reproduction

Run python tools/validation/china_camp_depth_20261231/depth.py STORE SCQC1.ocean OUTPUT.json with the 31 December verification snapshot and the NOAA file retrieved at 05:05:05 UTC. The script checks the original hash. Run pytest on test_depth.py.

## Record history

- 2026-12-31 · Registered the depth and direction splits before scoring. Inspected the NOAA file header and date span only.
- 2026-12-31 · All original records retained. The majority hypothesis failed even when counting each observation once.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/china-camp-depth-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/china-camp-depth-20261231.json)
