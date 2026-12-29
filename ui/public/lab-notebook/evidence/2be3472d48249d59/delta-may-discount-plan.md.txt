# Does attenuating later air departures protect the spring forecast in other years?

Registered before evaluation on December 29, 2026 UTC.

Reducing the weight of far-ahead weather helped after we saw spring 2026. Two earlier springs supply new forecast targets. Their observations have served as lookback history for summer studies.

Use the fixed lag-one correlation from 2021 and 2022 raised to d minus five for d beyond day five. Compare with short weather, seasonal, hold and the three-day smoothed rule. Keep the earlier heat model, interpolation, methods and guards. Check that the independent smoothed calculation matches the portable implementation to 1e-9°C.

Require paired full and week two RMSE and MAE improvements, no worse day 14 RMSE or full absolute 90th percentile error and no site above 5% RMSE loss against short and seasonal, in both areas each year. Report all misses. A pass warrants only a local candidate.

Sturgeon 2.1.3, development study. Use the existing 12 stations in two groups, 22 daily 08 UTC starts May 26 to June 16 in each of 2023 and 2024. Score the next 336 hours through June 30. Water history stops at issue by measurement time. Original receipt time is unknown. Require at least 18 paired hours for a daily mean. Keep unsupported sites on the reference. Overlapping dates, prior use as input history, and small geographic coverage limit independence. No protected windows or new fitting. Preserve the controls, dates, source records and all adverse changes.
