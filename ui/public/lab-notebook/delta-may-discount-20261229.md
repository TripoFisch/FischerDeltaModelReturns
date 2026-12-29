# Does attenuating later air departures protect the spring forecast in other years?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-may-discount-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Late weather discounting beat the short weather method in all four panels, but failed against seasonal timing in 2023.

## Question

Reducing the weight of far-ahead weather helped after we saw spring 2026. Two earlier springs supply new forecast targets. Their observations have served as lookback history for summer studies.

## Method

Use the fixed lag-one correlation from 2021 and 2022 raised to d minus five for d beyond day five. Compare with short weather, seasonal, hold and the three-day smoothed rule. Keep the earlier heat model, interpolation, methods and guards. Check that the independent smoothed calculation matches the portable implementation to 1e-9°C.

## Measured

Require paired full and week two RMSE and MAE improvements, no worse day 14 RMSE or full absolute 90th percentile error and no site above 5% RMSE loss against short and seasonal, in both areas each year. Report all misses. A pass warrants only a local candidate.

## Results

River RMSE fell from 0.8055 to 0.7955°C in 2023 and from 1.5884 to 1.5808°C in 2024 against short weather. Interior error fell from 0.6414 to 0.6336°C and 1.1718 to 1.1614°C. The earlier three-day calculation agreed to within 4e-15°C.

On day fourteen in 2023 the discounted forecast missed by 0.9181°C in rivers and 0.6596°C inside, compared with seasonal errors of 0.8856 and 0.6144°C. The week two tests against seasonal failed there too.

## Physics

A fixed historical decay of air temperature anomalies does not represent all weather transitions.

## Prediction

The 2026 follow-up did not pass every earlier spring test.

## Decision

Retain the comparison. Do not replace either reference with the discounted method.

## Limitations

Sturgeon 2.1.3, development study. Use the existing 12 stations in two groups, 22 daily 08 UTC starts May 26 to June 16 in each of 2023 and 2024. Score the next 336 hours through June 30. Water history stops at issue by measurement time. Original receipt time is unknown. Require at least 18 paired hours for a daily mean. Keep unsupported sites on the reference. Overlapping dates, prior use as input history, and small geographic coverage limit independence. No protected windows or new fitting. Preserve the controls, dates, source records and all adverse changes.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-29 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the comparison. Do not replace either reference with the discounted method.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-may-discount-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-may-discount-20261229.json)
