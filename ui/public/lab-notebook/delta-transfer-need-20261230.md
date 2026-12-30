# Can the model tell when it already agrees with a thermometer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-need-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Limiting each temperature correction to the scale of yesterday's model error was too restrictive. A different rule using the thermometer's own variability cut overall error from 0.580 to 0.566 °C but still missed the September safeguard.

## Question

Can yesterday's temperature error tell us whether the next correction is too large?

## Method

Replay the earlier water state. Bound the proposed correction using the preceding temperature residual against the original simulation.

## Measured

Pre-issue residual summaries, heat accounting and paired temperature comparisons after issue.

## Results

All seven warmup budgets reproduced the archived water states. The original duration check stopped on the last case before scoring. Its verified hydraulic clock includes 172 hours of warmup, against 168 for the other six. The measured histories all used only 25 hours.

Against 50,345 paired readings, the lead-by-lead bound scored 0.713 °C, and using one mean difference over the entire forecast scored 0.696. Both lost to the earlier 0.580 °C adjustment.

Weighting by past error relative to observed temperature variance scored 0.566 °C overall. It beat holding five times and the travel and weather run on seven dates. Excluding August still helped by 0.018 °C. Omitting individual stations left gains between 0.009 and 0.018 °C.

The variance rule improved day one from 0.247 to 0.238 and days two through seven from 0.481 to 0.450 °C. Week two worsened to 0.661 from 0.656 and the last partial day to 0.794 from 0.770 °C. September Rio Vista scored 0.332 against 0.221 °C for fallback.

Green range error was 19.3% against 17.2% held. The white range still lacked enough outside cases.

## Physics

A large forecast difference can reflect a real upcoming change even when the preceding mismatch was small. Observed variability offers a different scale but includes daily heating and measurement effects.

## Prediction

The exploratory variance rule improved the mean at the expense of later leads. The primary correction failed the overall, day-one and station comparisons.

## Decision

Reject the lead-by-lead bound. Carry the variance result forward for independent study only.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

The pre-issue comparison uses reconstructed water. A variance ratio is a sensitivity test and does not separate measurement noise from a changing river.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Reject the lead-by-lead bound. Carry the variance result forward for independent study only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-need-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-transfer-need-20261230.json)
