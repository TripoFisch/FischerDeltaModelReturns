# Were both ends of the Cache Creek forecast available at publication?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cache-issues-20261231.html) · Forecast scoring · 2026-12-31 · completed

Six connected river pairs have matching public forecasts and usable gauge histories at 137 launches. Two further pairs have no eligible matched history in this archive.

## Question

Which actual forecast issues preserve the upstream flow and measurements needed for a fair test at Yolo and similar connected rivers?

## Method

We checked all December launch receipts on the frozen Bay ledger and audited 141 live cycles. We required the same cycle, publication, exact target grid and units at both stations. We excluded ambiguous or later observations and acquisitions. An earlier stored snapshot could supply a previously captured reading.

The nearest usable reading could be at most six hours old. We required 96 preceding hourly estimates, allowed interpolation only across gaps of up to two hours between earlier readings and held the final reading to nominal issue. No verification database was opened. Gauge order, separation and tributary joins came from the archived USGS main-stem maps.

## Measured

Matched releases, publish and nominal dates, target spacing, mature windows, final measurement age and mapped separation in metres.

## Results

Rumsey to Yolo, Gridley to Star Bend, Bend Bridge to Colusa, Colusa to Wilkins Slough, Wilkins Slough to Verona and Newman to Crows Landing each supplied 137 launches across 27 UTC issue dates. Each supplied 64 nominal periods whose final targets had elapsed by the archive cutoff. The steps in each numerical forecast were one or six hours.

The oldest final reading across the retained pairs was three hours and fifteen minutes before nominal issue. At Cache Creek this was two hours and 45 minutes. The Verona to Freeport and Crows Landing to Vernalis pairs had no complete launches under these requirements. They cannot be used as matched transfer cases here.

## Physics

A pair on the same channel gives a travel path. It need not contain all contributing water. Several comparison reaches have tributaries between their gauges.

## Prediction

No discharge error was evaluated. The six eligible pairs permit a forecast replay with strictly earlier observed inputs and previously issued numerical guidance.

## Decision

Retain six pairs and their recorded exclusions for a separate forecast study. Keep the issue archive immutable.

## Limitations

The same station can move between model elements over time. Controls refer to numerical output at the public station and same release, without claiming identical mesh versions. The archive cannot certify each internal input used by the public forecast model.

## Reproduction

Run the inventory command in cache_forecast_20261231/README.md with the matching private ledger and mapped gauge files. The inventory names all source digests.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Retain six pairs and their recorded exclusions for a separate forecast study. Keep the issue archive immutable.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cache-issues-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cache-issues-20261231.json)
