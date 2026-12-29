# Which comparisons are supported at each lead?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-support-20261229.html) · Gridley flow · 2026-12-29 · completed

Deterministic and ensemble products cover different times and cannot share an unqualified fortnight score.

## Question

Can the software keep a short issued hydrograph separate from an extrapolation or a later forecast?

## Method

Freeze 08 UTC launches with targets +1 to +336 hours. Raw provider products require an unbroken time trace at each supported target and an archive modification stamp no later than launch. Report raw and common-support panels, day one, week two, day fourteen and full event scores. Put the provider-free tests at nominal 12 UTC on the same later targets, marking hours 337–356 beyond fourteen days. Forecast errors use paired measured targets only. Exclude the last hour twice as a stress and use a fixed three-hour reference delay. Pulses are known only at the next launch hour. Avoid duplicate scores when two products exist.

## Measured

Do not add a held agency tail to a raw comparison. Do not rank a model as independent if it used those agency predictions. Count unsupported observations, issues and tests separately.

## Results

The eligible deterministic winter product reached 220 hours past launch with 877 measurements. Carrying its final value later leaves 462 hours outside original support.

The ensemble covered 1,339 winter measurements. Of these 1,259 are within 336 hours from the nominal bulletin and 80 are later. The last 20 hours per start remain labeled separately.

## Physics

A forecast launch occurs 20 hours after nominal bulletin time. The two lead clocks answer different questions.

## Prediction

On the first 877 hours deterministic and ensemble-mean errors were 58.73 and 58.80 m³/s. The later deterministic carry cannot count as an issued prediction.

## Decision

Keep comparison horizons separate and score only common observed targets.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-support-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-support-20261229.json)
