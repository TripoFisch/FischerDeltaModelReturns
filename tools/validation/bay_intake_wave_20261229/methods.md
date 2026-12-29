# Tracking a change in the water already measured upstream

## Sources and clocks

Use the [prior pool archive](../bay_pool_waves_20261229/README.md) for WQ4 and WQ5. It requires paired oxygen and temperature values. Invalid pairs remain missing, including any simultaneous out-of-range temperature. Use the [branch archive](../bay_feather_outlets_20261229/README.md) and [autumn measurements](../bay_afterbay_fall_20261229/README.md) for ORF and FRA. This test scores only water temperature, in °C.

Use exact hourly timestamps on the fixed 08 UTC day boundary. For the alternative civil clock move all four records back one hour in summer and withhold the last slot. All tested days precede the repeated local autumn hour. A separate embargo removes the final slot without moving the clock. For each launch, remove all later recorded temperatures and verify that all 336 predicted hours remain unchanged.

## Signal and direction

Calculate signed correlations of changes one, six or 24 hours apart over offsets from −24 to +36 hours. A positive lag means the upstream instrument leads. Require at least 120 pairs and nonzero variability. Repeat the daily change comparison within each complete seven-day block, with no readings taken from the previous block. This restricts which offsets can have sufficient pairs. Record how often the highest correlation occurs at a positive lag, and the range at the nominal lag. That range is descriptive. Common daily forcing can persist in changes between days, and the strongest correlation is selected among many.

## Predictions

The primary comparison repeats yesterday's reading for the same hour and adds the difference between the appropriate upstream observation and the one 24 hours before it. Scenarios average this change over the nominal lag and its two neighbours, double the lag, reverse the sign, or substitute WQ5 seven hours farther upstream. Another adds the change since the last downstream observation's assumed departure to the held reading. Fit a comparison lag of zero to twelve hours to the highest positive daily-change correlation in the first summer. At zero no upstream observation can change the forecast. Missing upstream data keep the original estimate.

Require all 24 recent downstream hours at launch, and the full set of arriving upstream changes for the primary coverage gate. Keep the direct forecast equal to its own control beyond the supported arrival window. At day 14 every pulse has disappeared by design. This test offers no explanation for persistent changes in release temperature. Weight each matched forecast opportunity equally and compare a separate calculation giving each observed hour equal weight. Score a six-hour warning only on complete calendar days at FRA. The ±0.3°C stress affects verification only.
