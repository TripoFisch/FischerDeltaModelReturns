# Station support and the size of the remaining errors

Lower error is better. Each entry is a station on one start. The same observed conductivity sample is paired to the two predictions and to holding the issue reading. The seven-station tally preserves the earlier fixed benchmark. Port Chicago has a location conflict. Prisoners Point has ambiguous channel support. The five-station sensitivity omits both. Emmaton stays separate throughout.

These are reconstructions of historical conditions, using the shared October 3, October 18 and November 2 starts. They are useful for transport tests. They do not establish 14-day forecast skill or a competitor's operational horizon. Typical wins and losses are medians within each group, relative to DSM2 QUAL. Errors are in µS/cm.

Period | Stations | Wins | Equal | Losses | Mean Sturgeon RMSE | Mean QUAL RMSE | Mean hold RMSE | Beats hold | Typical win | Typical loss
 --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- 
Full 14 days | 5 | 10 | 0 | 5 | 607.94 | 616.17 | 1,011.56 | 7/15 | 8.09% | 0.40%
Full 14 days | 6 | 12 | 0 | 6 | 515.77 | 522.92 | 848.84 | 8/18 | 8.09% | 0.59%
Full 14 days | 7 | 14 | 0 | 7 | 853.08 | 859.41 | 1,266.42 | 11/21 | 6.28% | 0.40%
First five days | 5 | 10 | 0 | 5 | 593.32 | 606.86 | 950.60 | 7/15 | 13.34% | 0.50%
First five days | 6 | 12 | 0 | 6 | 502.83 | 514.14 | 798.13 | 8/18 | 12.28% | 1.21%
First five days | 7 | 14 | 0 | 7 | 851.02 | 860.91 | 1,190.79 | 10/21 | 8.61% | 0.50%
Second week | 5 | 10 | 0 | 5 | 626.97 | 631.68 | 1,053.34 | 9/15 | 4.40% | 0.43%
Second week | 6 | 13 | 0 | 5 | 532.08 | 536.50 | 883.16 | 9/18 | 3.35% | 0.43%
Second week | 7 | 14 | 0 | 7 | 851.64 | 855.61 | 1,330.83 | 12/21 | 2.85% | 0.30%

## How each place did over 14 days

Each row averages the three start-specific errors with equal weight. A positive mean margin is a win for Sturgeon. Readings count toward one place only. A model may still do poorly against the observations while beating another model.

Station | Won out of 3 | Sturgeon RMSE | QUAL RMSE | Hold RMSE | Margin in µS/cm | Sturgeon bias | QUAL bias | Location check
--- | --- | --- | --- | --- | --- | --- | --- | ---
Bacon Island | 3 | 105.94 | 126.54 | 71.99 | +20.60 | +102.96 | +124.40 | Nominal common site
Middle River | 3 | 55.46 | 60.16 | 29.42 | +4.71 | +52.96 | +57.90 | Nominal common site
Prisoners Point | 2 | 54.93 | 56.66 | 35.25 | +1.73 | +42.08 | +43.59 | Verify channel
Port Chicago | 2 | 2,876.94 | 2,878.36 | 3,771.92 | +1.42 | -2,540.64 | -2,540.35 | Verify kilometre
Collinsville | 1 | 1,306.49 | 1,305.87 | 2,450.09 | -0.61 | +276.88 | +267.93 | Nominal common site
Antioch | 0 | 1,203.76 | 1,195.62 | 1,943.64 | -8.14 | +905.79 | +889.34 | Nominal common site
Jersey Point | 3 | 368.04 | 392.64 | 562.63 | +24.60 | +212.22 | +242.91 | Nominal common site

## The cost of resolving the Port Chicago location

The [station register](west_field.md) distinguishes the measured kilometre 66 series and a calculated compliance series at kilometre 64. The existing model output is much closer to the latter position. Scores below compare only Sturgeon and the measurements from the original archive. Changing this output position does not change water or salt in the model.

Start | Available readings | Legacy position RMSE | Projected km 66 RMSE | Hold RMSE | km 66 bias
--- | --- | --- | --- | --- | ---
aug19 | 1276 | 1,805.87 | 2,855.64 | 4,299.20 | -2,331.48
sep03 | 1280 | 1,988.73 | 3,194.86 | 4,267.18 | -2,786.12
oct03 | 1274 | 2,865.02 | 4,240.92 | 3,866.61 | -4,001.40
oct18 | 1278 | 3,225.79 | 4,608.54 | 3,656.16 | -4,392.66
nov02 | 1290 | 2,540.02 | 3,773.07 | 3,792.98 | -3,513.05
nov19 | 796 | 2,322.95 | 2,979.96 | 4,263.39 | -2,089.49

The [daily cross-check](port-daily.json) compares eleven dates for which both daily values are available in the October excerpts. No complete 96-reading days were available. We report every available day and also a sensitivity requiring at least 87 readings. A day can be incomplete in both models, and high or low tides may be missing. Recompute both systems at the verified intake before replacing a comparison.

[See all station errors and uncertainty checks](magnitudes.md).
