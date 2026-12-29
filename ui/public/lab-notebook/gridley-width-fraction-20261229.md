# Does a mixed shoreline pixel carry more information than a yes or no water label?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-fraction-20261229.html) · Gridley shoreline and gauge context · 2026-12-29 · completed

Estimating a partial water fraction at mixed bank pixels slightly improved control error. It could not recover missing comparison dates.

## Question

Can a local pair of wet and dry spectral references reduce the day-to-day variation seen in the original map?

## Method

The original 18-scene experiment had no eligible same-year controls at matched release. Keep that failure. Use the same 2022 reference water eroded 20 m for a wet endpoint and the 35–60 m outer corridor as a dry endpoint. Compare linear mixtures in the green and near-infrared plane with a near-infrared-only variant. Use separate central and southern zones. Include the effect of digital values near the sensor floor. Recheck 2024 control fit and the original 2026 criteria.

## Measured

Require improved control error in both whole and stem regions over the fixed masks and the same original support criteria for any 2026 attribution. Do not turn a mixture fraction into an inferred depth.

## Results

The near-infrared endpoint method lowered whole-corridor 2024 leave-one-date-out error from 0.279 to 0.262 m and stem error from 0.289 to 0.269. The two-band method gave 0.271 m in both.

Whole-corridor rank correlation reached 0.952 with two bands. On six dates more than 40% of apparently wet reference pixels had near-infrared values at one count or below.

## Physics

Optical mixture at an edge can recover some area variation. A signal at the digital floor and uncertain vegetation or bank references limit the inference.

## Prediction

The exploratory measurement method improved a small earlier sample. It met no complete 2026 attribution gate.

## Decision

Keep fractional mapping for spatial tests only. It cannot replace stage readings or determine water depth.

## Limitations

Imaging diagnosis only, without changing any reported level or model. Hold a fixed corridor from the two earlier 2022 Gridley crops. Select up to eight 2024 and ten 2026 optical dates using only scene identifiers, coverage, dates and cloud metadata before comparing levels. Use 1600 m squares with green, near-infrared and scene classification from public Copernicus Sentinel-2 imagery. No 2025. Keep actual scenes and raw California data private with hashes. Retain unsupported scenes, gaps and coverage limits.

The satellite comparison observes open-water extent at particular overpasses. Stage and computed discharge are dependent, and neither air imagery nor a later release independently measures water depth or the station datum.

## Reproduction

Run python -B verify_final.py public for the public evidence check. Follow reproduce.md for an offline rerun using the archived optical subsets, CDEC responses and 2022 reference crops.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-fraction-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-width-fraction-20261229.json)
