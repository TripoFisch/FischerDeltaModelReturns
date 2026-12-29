# Can the astronomical tide carry a salt front through a twelve-cell column?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-advection-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

After the tide improved, a local phase lookup helped the velocity split more than a twelve-cell column driven by that tide.

## Question

Does the improved prediction of tidal motion carry through to salt differences and velocity at the actual acoustic depths?

## Method

Drive the frozen twelve-cell mechanism with compound astronomical predictions of current and two endpoint conductances. Compare harmonic and steady supply from the previous baseline, plus astronomical flow with held local mean endpoint chemistry. Extract a velocity average at each measured half and a salt difference at the Bay Point sensor pair.

In parallel, substitute astronomical tidal state in the travel analog. Compute acceleration and periodic excursion by centered difference and centered moving-mean removal of the integrated predicted discharge over 25 hours. Extend prelaunch and future clock for edge padding using the same astronomical equations. Compare phase alone, phase plus travel, and an equally weighted direct and travel estimate of salt. Keep mean flow unchanged in each method.

## Measured

Judge each velocity issue against the direct astronomical prediction and each salt issue against the fixed seven-harmonic and prior-mean controls, then against the direct astronomical prediction. Require lower RMS for every qualifying issue and no adverse station-level reversal evidence to recommend external testing.

## Results

Two-layer RMS averaged 13.35 cm/s for direct astronomical prediction, 13.43 for the moving endpoint column, 13.37 for fixed endpoint means and 13.21 with the phase lookup.

At Bay Point, direct astronomical difference RMS averaged 1,572 µS/cm, rising to 2,136 for the moving column and 2,277 with fixed chemistry. The phase lookup reached 1,573. It improved January but lost both summers.

At Toland in August 2021 the moving column missed by 4,255 µS/cm versus 1,033 for the direct fit. The earlier acoustic coverage is weak and the upper sensor height unknown.

## Physics

Local phase can proxy for lagged bed friction. The distant lower gauges do not determine the concentration range available to a local surface parcel.

## Prediction

The improved tide does not validate a vertical mixing mechanism. There is no consistent salt advantage from replacing the direct fit with the column.

## Decision

Reject the two column variants for station prediction. Keep the phase estimate as a separate current candidate.

## Limitations

Forecasting salt level is a different target from forecasting the measured difference. All method decisions use previously examined periods.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the two column variants for station prediction. Keep the phase estimate as a separate current candidate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-advection-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-layers-advection-20261229.json)
