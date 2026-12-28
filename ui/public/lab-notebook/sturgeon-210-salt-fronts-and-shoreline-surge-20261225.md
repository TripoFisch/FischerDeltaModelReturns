# Sturgeon 2.1 · Salt fronts and shoreline surge

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-210-salt-fronts-and-shoreline-surge-20261225.html) · Whole-system quality assessment · 2026-12-25 · completed

More salt left Benicia after the peak, but too much arrived earlier. A smoother Rotterdam profile missed independent chloride peaks. Shoreline waves could explain only millimeters of the missing crest at Keansburg.

## Question

Can we improve the predicted reading at a fixed depth, the removal of salt after a flood tide and the surge at the New Jersey shoreline without damaging other periods?

## Method

Freeze the best eligible salt reconstruction after 29 development periods. Compare it on the next two qualifying windows with all instruments fixed.

Use all 19 existing Benicia periods and a fixed tidal clock. Keep final-day mean error separate from root mean square error.

Hold the incident wave flux and gauge positions fixed across nine shoreline controls. Check the reported crest separately.

## Measured

Rijkswaterstaat chloride at three elevations at Rotterdam Lekhaven, with 28 independent tides in January and December 2018.

Benicia upper and deep conductivity, including 96 readings on 14 February 2024.

USGS water levels at Keansburg and South Amboy, including the published Hurricane Sandy crest.

## Results

Rotterdam’s false ten-minute fall shrank from 716 to 62 mg/L. The gauge rose 68 mg/L. Independent peak MAE increased from 755 to 776 mg/L.

Benicia post-peak RMSE fell from 2,815 to 1,787 µS/cm. Mean bias on the final day rose from +522 to +1,105 µS/cm.

The finest Keansburg grid peaked at 3.882 m against 4.206 m reported. Its crest came 12 minutes early.

## Physics

A moving boundary can cross a fixed sensor even when a modeled layer retains all of its salt. The reconstruction balances salt above and below the interface. At Benicia, bottom currents can run against the ebb. At Keansburg, waves can break over the wet part of a partly dry cell.

## Prediction

Both independent windows improved for deep chloride RMSE. Peak MAE increased. Benicia improved after the peak but regressed on surface error and ebb transport. The storm crest remained too low.

## Decision

Retain the previously accepted historical methods. Keep the three new candidates in research. The public scorecard remains at 18 green, eight amber and zero red.

## Limitations

The original 40-date search yielded one qualifying period. The supplemental order was committed before either independent simulation.

The storm has only 201 of 421 digital readings at Keansburg. The plot was excluded from scoring.

## Reproduction

From tools/validation/scorecard_20261225/eighteenth run python verify18.py. For a fresh simulation use the methods and archived input checksums.

## Record history

- 2026-12-25 · Published the eighteenth review with all three trials withheld and all checks preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-210-salt-fronts-and-shoreline-surge-20261225.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sturgeon-210-salt-fronts-and-shoreline-surge-20261225.json)
