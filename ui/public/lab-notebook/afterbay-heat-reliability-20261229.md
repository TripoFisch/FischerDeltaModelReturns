# Could the gain be a timing or thermometer coincidence?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-reliability-20261229.html) · Feather reservoir heat transport · 2026-12-29 · completed

The small seasonal performance differences change with assumed inlet or the weeks included.

## Question

Does the strongest changed 2023 method survive perturbations to source temperature, gate shares and outage timing?

## Method

Score alternate clocks, one-hour embargo, ±0.3°C launch thermometers, alternate upstream sensors and a stricter source gate. Compare with the baseline on paired support in each case. Check all observed unflagged hours, disjoint fortnight launches and week deletion. Report launch-block sensitivity, affected days, stage coverage and case-specific failures.

## Measured

Require improvement in full and final-day root mean square error at FTA and across the three lower Feather sites, no worsening in the nine-site aggregate, no site more than 0.05°C worse and no additional weekly warm misses or false alarms in each later summer. Retain timing, coverage and uncertainty checks. Gains on reviewed dates alone require a new test before deployment.

## Results

At FTA the strongest changed 2023 candidate was 0.0020°C worse in 2024 on the main clock. The finer numerical step was 0.0023°C worse. With WQ4 as the inlet proxy it was 0.0011°C better.

In 2026 the daily change at FTA ranged from 0.0054°C better to 0.0019°C worse when one launch block at a time was removed. In 2023 the changed method was worse than the original under every such omission.

## Physics

Changing the inlet proxy may also change the dates receiving a correction. The comparison cannot establish which site represents the actual inflow.

## Prediction

Small timing and source sensitivities undermine a claim of portable improvement.

## Decision

Reject the leading changed candidate as an operational method.

## Limitations

Historical forecast reconstruction using the earlier California release and temperature archives, NOAA GEFS control air and 39 launches in each of 2023, 2024 and 2026. Dates and known warm days have been studied. Satellite evidence informs the physical hypothesis only. No image, future reading, year-specific tuning, 2025 data or held-back date enters a predictor. The stations cannot establish actual storage geometry, exchange, inlet or discharge temperature, management action or animal response. Local research only.

Calibration and transfer dates were previously reviewed. Model storage and heat fluxes are idealized. A comparison on calendar days cannot verify real-time observation delivery, release depth or biological effects.

## Reproduction

Run python -B verify_final.py public to check the evidence. See reproduce.md for the offline numerical checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-reliability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-heat-reliability-20261229.json)
