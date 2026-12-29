# Does resolved shear predict the arrival of a warm pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-mixing-20261229.html) · River thermal pulses · 2026-12-29 · completed

Parcel simulations gave repeatable arrival times, but a seven-hour mean delay did not identify the best temperature history.

## Question

Can the Sturgeon shear and dispersion laws outperform a single measured delay as a forecast kernel?

## Method

Compare plug flow, first-passage dispersion and native parabolic shear paths over the aerial distance. Vary the assumed actively mixed depth and bed friction. Keep local intercepts separate from arriving upstream changes. Check mass, duration and uncertainty of the kernels.

## Measured

On the unchanged launches compare with the held value, prior daily mean and daily repetition. For a short-lead result require lower RMSE and MAE over hours 1–6 and 7–12 at the downstream site than all three controls, with one-hour and clock safeguards on each available date group. For an operational recommendation also require lower daily and day 14 error, complete support and no extra missed or false exposure alerts. Keep both fresh periods outside selection. No comparator model without an issue-matched record.

## Results

The mapped geometry yielded a nominal 26.1-hour transverse mixing time. The average resolved native arrival was 7.41 hours and ranged between 7.43 and 7.46 when changing particle count, seed or time step.

For the late 2024 and 2026 windows the locally anchored native arrival errors over 12 hours were 0.771 and 0.735°C. Bulk dispersion scored 0.707 and 0.761°C, pure delay 1.333 and 0.908°C, holding 0.623 and 0.494°C.

## Physics

Stable numerical arrivals do not resolve the real source footprint or establish full transverse mixing over this length.

## Prediction

No nominal seven-hour arrival law beat holding on both independent cases.

## Decision

Keep the native timing and mass checks. Test distinct flow paths on independent dates.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-mixing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-mixing-20261229.json)
