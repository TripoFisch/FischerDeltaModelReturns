# Would a weaker upstream signal help the other branches?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-sign-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Sending less of the same temperature change to the other branches would still increase their errors. The measured river heat helped Rio Vista, but the response elsewhere tended to move away from the temperatures people measured.

## Question

Is an adverse response too large or does it point away from the measured temperature even at small amplitude?

## Method

Use the paired errors from the unchanged model, the measured daily Freeport replay and the sign-reversed comparison. For each station and start, recover how much the simulated change points along the original error, and how much squared change was added. Check that the two terms reproduce both comparisons.

Calculate the change in mean square error when only a quarter or half of the same response reaches the station. Average starts equally. Require both the direction and the conclusion to survive leaving out each start. Keep the same station selection and compare the solver and combined estimates separately.

## Measured

Use the earlier matched station and start records. Positive change in mean square error means a loss, negative means a gain. If the change points along the existing error on average, adding any positive multiple of that fixed response increases squared error. The test chooses no station-specific scaling.

## Results

At Rio Vista the full daily change reduced the combined estimate's mean square error by 0.0596°C². Half the change reduced it by 0.0479°C² and one quarter by 0.0284°C². The direction survived every omission for both original estimates.

At HOL the error increased by 0.0518°C² with the full response and 0.0121°C² with a quarter. OH4 increased by 0.0356 and 0.0086°C², respectively. The direction of the change was unfavorable even at small amplitude.

The same unfavorable direction survived every omission at TRN and MAL for both estimates. BDL also worsened at each tested fraction on average, but its classification was sensitive to which starts were retained.

## Physics

The simulated heat response generally points the wrong way in the other channels. A smaller copy of that response can reduce the harm without making it helpful.

## Prediction

No new forecasts were generated.

## Decision

Test heat carried by other sources and changes in pathway timing. Keep a common physical model and avoid station-specific attenuation.

## Limitations

This follow-up examined a previously observed pattern and used later measured temperatures. It does not forecast a future response. The calculation scales the change at a site. A real change to discharge, mixing, heat exchange or upstream temperature can also change its timing and shape.

The test identifies a mismatch. It cannot determine whether the cause is upstream heat, a competing source, incorrect transport or the station's location.

## Reproduction

Run scaling.py with assertions enabled to reconstruct every result from the retained residuals. README.md describes the full private transport reruns.

## Record history

- 2026-12-30 · Registered this algebraic diagnosis after examining mean and variability errors, before calculating the signed interaction or reduced magnitudes.
- 2026-12-30 · Fixed response scaling could not explain the adverse transfer. No fitted attenuation or forecast change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-sign-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-sign-20261230.json)
