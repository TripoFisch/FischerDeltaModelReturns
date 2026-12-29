# Do better station locations improve Sacramento forecasts?

Colusa's surveyed map marker falls about 1.4 km upstream of its configured position. Moving Bend and Colusa to their stable projected locations shifts the two modeled travel times by about 23 minutes in opposite directions. In the fall 2024 test, correcting the locations alone **raised** combined hourly flow error from 84.66 to 85.01 m³/s. The Wilkins reach got worse in both seasons. The imagery and station markers are useful clues. They do not justify a live change to the travel coordinates.

## Spreading the wave helped more

With measured upstream flow, breaking each reach into 12 temporary stores reduced root mean square error from 82.16 to 75.91 m³/s in winter and from 84.66 to 81.21 in fall. It also cut the error in six-hour changes at the two gauges from 46.93 to 24.03 and from 23.29 to 16.80. A single delay carries a sharp spike intact. The stores spread its arrival over several hours without losing any of the water.

Peak timing still got worse at both stations in fall. The modeled Colusa peak was 23 hours early and Wilkins peaked four hours late. The single delay missed those peaks by 21 and three hours. One whole-period maximum can also select a different storm. Treat large peak offsets in this study as a warning to compare individual waves.

## Actual forecast comparisons

CNRFC's archived forecast at Bend supplied both reaches. Direct NOAA predictions for Colusa and Wilkins serve as a comparison. All values below are combined hourly RMSE in m³/s. Lower is better.

Period | Product | Hold last observation | Direct NOAA | Route with one delay | Route with 12 stores
---|---|---:|---:|---:|---:
Winter, four issues | Deterministic, nine days | 275.5 | 100.1 | 89.0 | 83.5
Winter | Ensemble mean, 14 days | 265.8 | **91.0** | 101.6 | 98.5
Fall, eight issues | Deterministic, nine days | 505.1 | 217.0 | 203.2 | 198.8
Fall | Ensemble mean, 14 days | 499.0 | 294.7 | 252.2 | **250.6**

At day 14 alone, the stores improved fall error from 329.8 to 293.0 m³/s against direct NOAA, but winter error increased from 128.4 to 179.5. The fall 14-day route missed 773 high gauge-hours compared with 1,028 for direct NOAA. False alarms rose from 68 to 97. In the shorter fall forecast, mean absolute error rose from 104.2 to 113.6 even as RMSE fell.

**Decision** — retain the current model. The fall result depends strongly on which upstream forecast is supplied. Replacing NOAA at Colusa and Wilkins with a fixed-delay route already accounts for most of the gain. A follow-up should match individual high-water pulses and examine lateral runoff and net bypass flow without tuning route length to the storms.

[Comparison tables](comparison.md) · [Frozen design](design.md) · [Mechanisms and limitations](methods.md) · [Offline replay](reproduce.md) · [Public and private checksums](receipts.json)

