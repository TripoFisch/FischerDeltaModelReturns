# What do we miss when we keep one forecast value every six hours?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-forecast-sampling-20261231.html) · Forecast verification · 2026-12-31 · completed

After the first two days, the station archive keeps four forecasts per day. Tides and daily temperature peaks can fall between them.

## Question

How much would that spacing change measured error in an interval where we kept every hour?

## Method

Compare exactly the same complete published forecast windows with all hours retained and with the values thinned to six, three or two hour intervals. Try every six-hour starting phase.

Use the existing forecast report cutoff and weights. Count all lost station coverage and require at least five complete starts per station.

## Measured

Forecast error, percentage change at each station and missed observed high and low values.

## Results

In 3,209 complete 24-hour windows across 65 station series, the median absolute change in flow error was 6.65% at six-hour spacing. At two hours it was 1.19% and at three hours 2.43%. We set aside 358 incomplete windows. Another 31 historical station mappings had no complete block.

The six-hour clock made the signed median change look 5.89% better across the 21 flow gauges. Starting the same clock four hours later made the estimated errors 3.22% larger than hourly. The water and the forecasts were identical.

The median absolute change was 1.65% for salinity, 2.24% for conductivity and 1.61% for temperature. The median missed daily temperature peak was 0.11°C. None of the station error denominators were zero.

## Physics

The six-hour grid undersamples change between the four retained times, including part of the daily temperature range.

## Prediction

Thinning changed the error we would report for the same water forecast. There was no change to the solver.

## Decision

Flow passed the threshold for testing extra hourly retention in a private issue. Keep the historical score sample unchanged until the storage, time and receipt checks pass.

## Limitations

The control uses forecast hours 12 to 35. This does not recover missing data on days three to fourteen. Earlier issues overlap, hourly matching can miss shorter fluctuations, and different stations respond to different tides and release schedules.

The direction and size of the difference depend on the phase and the gauge. These observations establish sampling sensitivity, without assigning a cause or a fish response.

## Reproduction

Run sample.py with the private observation store as its argument using the project Python environment. The report gives both database digests. The linked scoring code resolves clock eligibility and duplicate station mappings. Three constructed checks cover offset, phase, missing values, forecast start and denominator handling.

## Record history

- 2026-12-31 · Registered the window, coverage and thresholds before calculating the differences.
- 2026-12-31 · Paired 65 station series and compared the six clock offsets. Retain the original scores and test hourly storage separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-forecast-sampling-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-forecast-sampling-20261231.json)
