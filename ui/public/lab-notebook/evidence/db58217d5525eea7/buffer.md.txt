# Does extra thermal delay help throughout the season?

On the 426 summer and autumn starts, the extra delay improved on three-day smoothing in both areas in 2024. Smoothing had lower mean error in both areas in the other two years. We kept the current settings.

Each value is the RMSE of daily water temperature in °C at paired hours. **Short** uses air through day five. **Smooth** averages three days of air departures beyond day five. **Memory** starts with the day-five departure and blends in later days using each station's thermal retention. **Fixed** carries the day-five departure unchanged. **Fade** allows that single departure to decay. **Buffer** uses memory with a three-day starting value.

Year | Area | Days ahead | Pairs | seasonal | short | smooth | memory | fixed | fade | buffer
---|---|---|---:|---:|---:|---:|---:|---:|---:|---:
2023 | rivers | All | 11,393 | 1.0559 | 1.0045 | 0.9904 | 0.9912 | 0.9932 | 0.9968 | 0.9939
2023 | rivers | 8–14 | 5,680 | 1.1925 | 1.1599 | 1.1395 | 1.1411 | 1.1446 | 1.1498 | 1.1454
2023 | rivers | 14 | 811 | 1.2076 | 1.1913 | 1.1849 | 1.1908 | 1.1985 | 1.1912 | 1.1933
2023 | interior | All | 11,095 | 0.8987 | 0.8459 | 0.8241 | 0.8270 | 0.8298 | 0.8363 | 0.8294
2023 | interior | 8–14 | 5,542 | 1.0615 | 1.0202 | 0.9878 | 0.9928 | 0.9974 | 1.0072 | 0.9965
2023 | interior | 14 | 793 | 1.1010 | 1.0726 | 1.0509 | 1.0576 | 1.0656 | 1.0683 | 1.0601
2024 | rivers | All | 11,367 | 1.0741 | 0.9983 | 0.9723 | 0.9677 | 0.9677 | 0.9814 | 0.9743
2024 | rivers | 8–14 | 5,688 | 1.2421 | 1.1808 | 1.1422 | 1.1349 | 1.1351 | 1.1566 | 1.1451
2024 | rivers | 14 | 813 | 1.3222 | 1.2734 | 1.2531 | 1.2397 | 1.2388 | 1.2587 | 1.2490
2024 | interior | All | 11,104 | 1.0072 | 0.9361 | 0.9056 | 0.9015 | 0.9018 | 0.9181 | 0.9073
2024 | interior | 8–14 | 5,545 | 1.2143 | 1.1503 | 1.1052 | 1.0988 | 1.0992 | 1.1246 | 1.1075
2024 | interior | 14 | 790 | 1.3449 | 1.2985 | 1.2651 | 1.2535 | 1.2531 | 1.2812 | 1.2618
2026 | rivers | All | 10,711 | 0.9438 | 0.9044 | 0.8894 | 0.8972 | 0.9028 | 0.8998 | 0.9027
2026 | rivers | 8–14 | 5,307 | 1.1134 | 1.0863 | 1.0643 | 1.0777 | 1.0871 | 1.0812 | 1.0860
2026 | rivers | 14 | 752 | 1.1679 | 1.1505 | 1.1428 | 1.1615 | 1.1774 | 1.1545 | 1.1689
2026 | interior | All | 11,002 | 0.7932 | 0.7477 | 0.7232 | 0.7306 | 0.7358 | 0.7388 | 0.7353
2026 | interior | 8–14 | 5,474 | 0.9397 | 0.9087 | 0.8718 | 0.8842 | 0.8929 | 0.8968 | 0.8915
2026 | interior | 14 | 779 | 0.9535 | 0.9378 | 0.9078 | 0.9254 | 0.9407 | 0.9346 | 0.9317

The three alternatives never beat Memory in mean error in any year and area. Its worst day-fourteen reversal against Short was in 2026 rivers. The 752 paired days gave errors of 1.1615°C with Memory, 1.1505°C with Short and 1.1428°C with Smooth.

## Temperature excursions

The table sums forecast days across two sturgeon temperature ranges, three years and two areas. One water day can contribute to both ranges and to multiple starts. A protected comparison requires no additional missed or false excursions against Seasonal, Short and Smooth in that area, year and temperature range.

Method | Missed | False | Protected out of 12
---|---:|---:|---:
seasonal | 4,919 | 5,557 | -
short | 4,559 | 5,290 | -
smooth | 4,445 | 5,168 | -
memory | 4,472 | 5,140 | 2
buffer | 4,466 | 5,161 | 3

All twelve comparisons had measured excursions. Both delays reduced aggregate false alarms relative to Smooth while increasing misses. The [complete results](buffer-results.json) include the half-degree sensitivity and all site checks. See also [earlier springs](may.md) and [daily seasonal performance](long-weather.md).
