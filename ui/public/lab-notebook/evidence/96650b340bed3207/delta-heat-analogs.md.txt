# Look for the same water-temperature trajectory on different dates

The signed correction improved the average point prediction but lost in week two. Register this question before computing new trajectory matches. Keep the same six thermometers, frozen replay clock and comparison set as the [signed-error experiment](delta-heat-tails.md). Use only complete earlier windows, excluding the entire current start. Record retrieval delays. Use full simulation quarters to calculate the features even where a gauge did not report. Use the same four lead bands at training and test. Keep the short final days with their available hours.

For each day in the predicted trajectory take the mean simulated temperature relative to its own first-day mean for both the thermal fallback and the weather-plus-travel calculation. Also calculate each model's daily change from the prior simulated day, zero on day one. Use simulated daily means only. No later gauge data enter these features. As a separate feature take the initial difference of the two first-day means. Analyze each lead band separately with these frozen choices.

1. Equal day control. Balance starts, then sensors in each start, then available days per station. Give each verified quarter in a day an equal portion of that day. Estimate the 10th, 50th and 90th percentiles of earlier signed errors.
2. Trend. Weight earlier days by similarity in the first two relative temperatures only.
3. Weather transition. Weight by the two daily changes only.
4. Combined. Match on all five features including the initial difference.

Scale distances by the root mean square deviation from the weighted training mean of that feature. Ignore constant dimensions. Multiply the original weights by exp(-0.5 times the sum of squared standardized differences). Renormalize in log space. Mix in a fraction 1/(1+N) of the balanced day distribution, with N the inverse sum of squared normalized weights by earlier start. This limits the influence of a lone analogue. No extrapolation beyond the previous signed errors. Calculate the effective number of supporting starts. Only match when the entire earlier observation window has ended. No geographic exception or timing adjustment.

Use all [signed-error scoring and safety checks](delta-heat-tails.md), including both tail counts and leave-one-start sensitivity. Report the shorter day 14 separately. Compare point estimates with the original uncorrected forecast, holding, and the equal day control. The water model itself never takes feedback from these estimates. No claims of real-time availability, independent validation or trusted error bars.
