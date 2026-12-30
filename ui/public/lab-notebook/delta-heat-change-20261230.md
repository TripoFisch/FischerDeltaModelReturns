# Can the past week of heating or cooling guide a forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-change-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Using how consistently the previous week cooled the water reduced average error to 0.558°C. The improvement over the earlier 0.580°C method reversed when one start was left out.

## Question

Can pre-issue surface heat or measured temperature changes explain the split between summer and autumn forecast errors?

## Method

At each station estimate the previous seven days of surface heat input using the model heat equation and observed water temperature. Average exact quarter hours in each day. Compare the heat input with the trend of daily thermometer means.

Combine two earlier forecasts at the measured point. One lets temperature differences decay with the water. The other separates original water, heat exchange and incoming water. Give the first more influence when cooling is consistent. Try the sign of surface heat alone, the consistency of that sign and the measured temperature trend.

## Measured

Use 50,345 matched observations in 39 station and start combinations at six thermometers. Average the station root mean square errors within each date, then weight seven dates equally. Compare holding the last measurement and earlier point estimates.

## Results

All 39 histories had seven eligible days. Of 26,149 earlier measurements, none had documented archive retrieval by issue. The estimated surface heat balance indicated cooling in 34 cases. It agreed in direction with measured change in 35 of the 39 cases.

The original corrected simulation scored 0.816°C. Equal weighting of the two previous point forecasts scored 0.624°C. The sign of net heat gave 0.560°C, weighting by cooling consistency gave 0.558°C, and thermometer trend gave 0.578°C. Holding scored 0.847°C and the older forecast that discounts weather disagreement scored 0.580°C.

Cooling consistency improved all six site means against both the simulation and holding. It scored 0.212°C on day one and 0.678°C during the available part of week two, compared with 0.259 and 0.965°C for holding.

The consistency method won five starts against the older disagreement forecast and four against holding. In its weakest six-start comparison it lost to the older forecast by 0.011°C. At Rio Vista on September 18 it worsened the corrected simulation by 5.5%, just beyond the 5% safeguard.

## Physics

The previous energy balance provided useful context, but the September surface heat loss did not predict the next week reliably. Changes in weather and heat brought by the river may both matter.

## Prediction

The improvement appeared at every station on average. The date and Rio Vista checks still failed.

## Decision

Keep the result for comparison. Test whether the weather forecast itself can identify a change in heating before relying on recent conditions.

## Limitations

These are retrospective estimates for monitored locations only. Weather was a regional estimate and the point sensors do not resolve a whole channel. Surface cooling need not cause the observed change. Instruments, advection or storage can affect that relationship.

These seven starts informed development. No independent season or on-time receipt is established. Day fourteen is incomplete.

## Reproduction

Run verify_public.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered surface flux, coherent cooling and direct thermometer-change rules prior to calculating heat histories or candidate scores.
- 2026-12-30 · Completed the three signals and unweighted control. Preserved the failure on the September and date omission checks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-change-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-change-20261230.json)
