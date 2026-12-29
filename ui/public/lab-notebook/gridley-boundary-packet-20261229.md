# Can a nonlinear flood-wave packet improve timing without changing final flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-packet-20261229.html) · Gridley flow · 2026-12-29 · completed

A simple distributed arrival sometimes beat more elaborate pulse models.

## Question

Is a large gate movement at higher discharge better represented by a fast crossing with a finite spread?

## Method

Construct a fixed symmetric packet with weights 1:2:1 at two, three and four hours. Compare travel speed scaling with the historical Gridley area fit from 1987–1998 at each observed release, and an amplitude-dependent version using a bounded three-hour center for major pulses and the existing 2021–22 constrained fit under quiet conditions. Give each released increment a nonnegative unit-sum kernel. Check rising and falling steps, short impulses, repeated changes and no-change histories. Use current and earlier observations only. Test with and without the remaining-flow correction from the arrival experiment. No season-specific refit.

## Measured

Report hydraulically conserved packets separately from gauge-based updates, which may alter volumes. Require support beyond the August 2024 changes and repeat the seasonal and missingness checks. No hidden reclassification of unobserved pulses.

## Results

At winter lead three a fixed 1:2:1 packet gave 16.73 m³/s, compared with 17.73 for translation, 22.16 for speed from the area curve and 19.04 for amplitude-dependent timing.

In summer 2024 fixed spreading gave 14.55 against 14.18 for translation. In summer 2023 even the combined residual packet lost to persistence.

## Physics

Unit-sum travel weights preserve the final increment. An old local area fit may still predict the wrong travel speed for the reach.

## Prediction

The fallback methods do not give consistent pulse gains.

## Decision

Keep the fixed packet as a diagnostic. Reject replacement of the current forecast.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-packet-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-packet-20261229.json)
