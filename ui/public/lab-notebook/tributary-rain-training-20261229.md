# Can historic rainfall teach a storm response before launch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-training-20261229.html) · Weather and runoff · 2026-12-29 · completed

The training years show distinct rain response times and substantial differences across the channels.

## Question

How much training support exists for physical rainfall–flow response in the three exposed tributaries?

## Method

At each of Cow, Cottonwood and Battle divide the measured drainage into lower, middle and upper longitudinal equal-area thirds. Acquire daily precipitation and minimum/maximum air temperature from NASA Daymet for one in-basin pixel per third, 2018–2022 only. Check for snow proxies, missing days, area representativeness, and differing scales. Exclude Clear from weather conversion because of Whiskeytown Reservoir. Assess graph shape and any precipitation timing ambiguity against approved daily gauge readings before deciding how to convert rain. No challenge lookups.

## Measured

Retain day-of-year, units and exact chronology. Drop missing days including December 31 of leap years from training. Never use this reanalysis in inference, even for launch conditions. No spatial downscaling claim from three points per watershed. If data are unavailable retain the source failure and use a separately registered simpler simulator.

## Results

Each pixel has 1,825 valid weather days in 2018–22. The basin estimates exceed 25 mm of daily precipitation on 61 Cow days, 37 Cottonwood days and 55 Battle days. Estimated but approved daily flows include 132 Cottonwood records.

Flow change was most correlated with the preceding day’s precipitation at all three gauges. Precipitation on days averaging at or below freezing accounted for 3.5% of Cow, 11.6% of Cottonwood and 17.8% of Battle pixel totals.

## Physics

Antecedent storage, cold uplands and travel times can affect daily flow. Three training pixels per basin do not capture actual storm structure.

## Prediction

No future Daymet forcing enters a forecast. This result concerns training support only.

## Decision

Use a nonnegative two-day response as a control. Keep explicit soil storage, snow partition and analogues as competing experiments.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-training-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-training-20261229.json)
