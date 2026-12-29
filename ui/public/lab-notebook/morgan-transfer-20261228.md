# Does yesterday have to agree with the day before?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/morgan-transfer-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Requiring two recent days to agree weakened Morgan City temperature forecasts.

## Question

Can a conservative test of recent station errors beat a longer average in a separate river?

## Method

Use morgan_heat_20261227 measured temperatures and existing daily predictions, 25 historical starts and both two and six hour cutoffs. Compare the previous 72-hour start, fixed, holding, and the smaller common-sign offset in the last two complete 24-hour blocks ending at the cutoff with unchanged decay. Require at least 20 observations per block. Disagreement or inadequate readings retain fixed. Score all starts on identical support.

## Measured

Require lower whole-run and second week errors at both cutoffs versus the 72-hour start, no loss of wins against holding. Transfer a successful consistency check only, never the timescale or heat magnitude.

## Results

At a two-hour delay, full RMSE rose from 0.9943 to 1.0072 degrees Celsius. At six hours it rose from 1.0025 to 1.0188.

The second week also worsened at both delays over the 25 starts.

## Physics

A real change can be rapid enough to fail this agreement test.

## Prediction

The existing 72-hour treatment remained stronger.

## Decision

Reject this replacement. Test time-varying memory and a level estimate that removes predictable daily oscillations.

## Limitations

Data are development replays. Use no future information for corrections. Preserve earlier hidden windows. Leave operational forecasts alone. A pass qualifies a method for a separate Bay experiment only. Never transplant fitted coefficients or claim issued forecast skill.

Starts can overlap. This says nothing directly about Delta salt.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Reject this replacement. Test time-varying memory and a level estimate that removes predictable daily oscillations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/morgan-transfer-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/morgan-transfer-20261228.json)
