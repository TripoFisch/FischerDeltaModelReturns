# Does the improved air ensemble still work with missing thermometer donors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-pairshadow-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The offline implementation reproduced both air forecasts. Dropping any single donor still gave a smaller mean temperature error than the earlier physical estimate with the same donor missing.

## Question

Can a standalone temperature estimator reproduce both air members and protect the gain if one upstream source disappears?

## Method

The two thermal replays disagree about the forecast air level. Their equally weighted predictions improved the six earlier and ten additional thermometers. A gain concentrated in one supplying station or one day would be less credible.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

The seven launches covered 94 gauge and date combinations. Applying three air inputs to two clocks and seven donor selections required 3,948 thermometer estimates. The unaltered comparisons reproduced the earlier paired errors to within 0.00000001°C.

With fresh reports at six and ten gauges, the paired forecasts had errors of 0.5066 and 0.6740°C. Water with the same air inputs averaged 0.8010 and 0.9476°C. Holding averaged 0.8469 and 0.9832°C. The five sites reporting every time improved from 0.7155 to 0.6926°C.

For days 8 through the supported part of day 14, the pair reached 0.5249 and 0.7688°C. On the partial last day alone it reached 0.5801 and 0.8337°C. At Old River the full period improved from 0.501 to 0.487°C, but joint wins against water and holding fell from six launches to four.

At four hours of delay the pair reached 0.5303 and 0.6986°C. Omitting one launch reversed the advantage over the rolling method in the earlier group. At ten gauges daily changes missed by 0.3531 versus 0.3522°C for the earlier single-air physical forecast with fresh inputs.

The paired interface reproduced all 1,316 scenario and donor combinations, including 12 labeled fallbacks. Five synthetic checks verified both scenarios and their refusal of inconsistent inputs.

## Physics

The local heat response and channel flows enter separately for each forecast. Each member uses only the corresponding air and water scenario. Averaging the two thermometer estimates leaves heat and volume unchanged.

## Prediction

For fresh reports the middle 95% of resampled launch differences against the earlier single-air physical forecast spanned −0.058 to +0.015°C and −0.064 to +0.005°C. Neither rules out a loss.

## Decision

Keep the portable pair offline for later comparison using a new weather period and receipts for every input. Do not change the model or issue an accuracy claim.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_pairshadow.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:27:29.097710+00:00.
- 2026-12-30 · Keep the portable pair offline for later comparison using a new weather period and receipts for every input. Do not change the model or issue an accuracy claim. Recorded at 2026-12-30T18:30:49.684580+00:00.
- 2026-12-30 · Clarified the earlier comparison methods for the 24-hour change and single launch omission. All estimates and criteria are unchanged.
- 2026-12-30 · Verified the standalone paired adapter against the registered comparisons. No forecasts or scores changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-pairshadow-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-pairshadow-20261230.json)
