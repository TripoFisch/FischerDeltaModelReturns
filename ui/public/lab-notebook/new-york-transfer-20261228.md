# Can current timing learned before issue carry into later tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-york-transfer-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Rotating the predicted tide from a two-day fit failed the New York screen.

## Question

Can a two-day tidal phase estimate sharpen reversals in New York before a Bay test?

## Method

Use original kills.sample(False) and the October source in scorecard_20261225 with meters n06010 and n07010 and historical section speeds. Start Oct 8 and Dec 9, spin up 48 hours, then 48 hours for an M2 fit with intercept and trend, then the next five days or available support. Fit through the cutoff only. Exclude interpolations reaching beyond it. Rotate only modeled 12.4206 h tide by at most a quarter period. No gain or water changes. Compare raw, adjusted and holding the last speed before issue. Match reversals of like direction once within three hours and require two readings either side.

## Measured

Require 75% history support, lower typical reversal error and RMSE in a majority of pairs, no RMSE loss above 5% and no overall loss in directional agreement. A short speed test alone cannot authorize changing water or salt.

## Results

Both October speed errors rose by more than 5%. Gains in December did not protect the other period.

## Physics

A single constituent cannot separate every phase and amplitude error in 48 hours.

## Prediction

Four meter and date pairs were checked at the same times.

## Decision

Reject the phase adjustment and investigate the size of the reversing current.

## Limitations

Data are development replays. Use no future information for corrections. Preserve earlier hidden windows. Leave operational forecasts alone. A pass qualifies a method for a separate Bay experiment only. Never transplant fitted coefficients or claim issued forecast skill.

These are historical point speeds.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Reject the phase adjustment and investigate the size of the reversing current.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-york-transfer-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-york-transfer-20261228.json)
