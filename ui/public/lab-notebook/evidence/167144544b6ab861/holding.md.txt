# When does holding the last reading win?

The reference Sturgeon model had smaller conductivity error than a constant reading at **96 of 231** station-start pairs. This includes 23 of 48 pairs at eight stations kept out of the starting analysis. The average station-start RMSE was **436.12 µS/cm** for Sturgeon and **601.71 µS/cm** for holding. Large wins can lower the average even when most comparisons are losses. See the [daily results](days.md) for margins, times and eligibility.

Consider the change from the issue reading. Call the modeled change x and the measured change y. The increase in mean squared error relative to holding is the mean of x² minus twice the mean of xy. If the product averages zero or less, even a smaller positive fraction of the forecast change cannot help. An overshoot means some smaller fraction would have helped in hindsight. This does not give a coefficient to use in advance.

For each component, we compare the average change in 25-hour blocks and the remaining swings separately. The block means are weighted by their number of readings. Their contributions to the difference in squared error add exactly. Repeating with 24-hour blocks gives similar results. Residual swings include more than the astronomical tide.

Scope | Window | Won | Overshoot | Wrong direction or zero | Level dominated losses | Both parts worse
---|---|---:|---:|---:|---:|---:
all | whole | 96/231 | 82 | 53 | 115 | 98
all | d1-2 | 65/229 | 81 | 83 | 139 | 117
all | d3-5 | 88/230 | 86 | 56 | 120 | 94
all | d6-10 | 105/231 | 71 | 55 | 100 | 81
all | d11-14 | 105/231 | 62 | 64 | 107 | 87
all | week2 | 104/231 | 65 | 62 | 109 | 92
all | d14 | 113/218 | 49 | 56 | 89 | 71
held | whole | 23/48 | 18 | 7 | 23 | 15
held | d1-2 | 20/47 | 16 | 11 | 25 | 18
held | d3-5 | 20/48 | 18 | 10 | 26 | 18
held | d6-10 | 26/48 | 15 | 7 | 18 | 10
held | d11-14 | 22/48 | 16 | 10 | 23 | 16
held | week2 | 23/48 | 17 | 8 | 22 | 14
held | d14 | 22/44 | 14 | 8 | 18 | 11

## The tests that changed the prediction at a gauge

These experiments leave channel water and tracer mass unchanged. Only inputs with earlier readings can receive a point adjustment. The paired QUAL stations are excluded from this adjustment. A correction can help local interpretation without fixing the water delivered to another station.

A gain learned from earlier completed starts raised the number of wins substantially but damaged individual stations. Replacing the initial level with a time-limited correction helped more consistently. The surviving-water estimate only acts on the remaining share of the original water. It uses the model's first 25 hours available at issue and the previous 25 hours of measurements. It subtracts the larger of 5 µS/cm or 3% from the absolute discrepancy, then one standard deviation of earlier readings. These are assumptions about uncertainty, not field specifications.

The change column averages percentage changes in paired RMSE. Negative values mean smaller errors. Worst is the largest percentage increase across any of seven lead windows. The last column shows the number of negative predictions in the raw point method before flooring for the diagnostic. Any such result disqualifies the method.

Method | Change | Beats hold / 231 | Days 1–2 | Week 2 | Worst | Where and when | Negative values
---|---:|---:|---:|---:|---:|---|---:
untouched | +0.000% | 96 | +0.000% | +0.000% | +0.00% | OH4, aug19, whole | 0
onlylevel | +3.599% | 100 | +2.731% | +3.515% | +228.77% | Sacramento R at Mallard Island, nov02, d14 | 0
onlyswing | +3.693% | 87 | -19.751% | +16.176% | +703.39% | Montezuma Slough at National Steel, nov02, d3-5 | 2,129
wholegain | -3.620% | 134 | -16.421% | +2.680% | +445.90% | Montezuma Slough at National Steel, nov02, d3-5 | 0
separate | -3.445% | 133 | -16.699% | +3.077% | +458.64% | Montezuma Slough at National Steel, nov02, d3-5 | 0
lastcycle | -0.725% | 112 | -27.026% | +12.286% | +723.63% | Union Island, oct03, d3-5 | 2,029
onecycle | -2.976% | 100 | -16.857% | -0.007% | +39.61% | Union Island, oct03, d1-2 | 86
residence | -0.647% | 98 | -4.092% | -0.000% | +15.76% | Middle R at Undine Road, oct03, d3-5 | 15
localgain | -1.113% | 107 | -14.511% | +4.104% | +645.54% | Doughty Cut above Grant Line Canal, nov02, d6-10 | 0
unanimous | -3.183% | 108 | -10.789% | -0.055% | +550.85% | Rough and Ready Island, oct18, d6-10 | 0
allmiss | -0.705% | 103 | -7.476% | +2.212% | +550.85% | Rough and Ready Island, oct18, d6-10 | 0
mixoldfull | -0.612% | 98 | -3.798% | -0.000% | +14.30% | Union Island, oct03, d1-2 | 0
mixoldoutside | -0.486% | 98 | -2.735% | -0.000% | +3.46% | Union Island, oct03, d1-2 | 0
mixoldweighted | -0.578% | 98 | -3.512% | -0.000% | +10.85% | Union Island, oct03, d1-2 | 0
pusholdfull | -0.307% | 97 | -1.784% | +0.000% | +7.87% | Union Island, oct03, d1-2 | 0
pusholdoutside | -0.255% | 97 | -1.362% | +0.000% | +1.79% | Union Island, oct03, d1-2 | 0
pusholdweighted | -0.295% | 97 | -1.686% | +0.000% | +5.88% | Union Island, oct03, d1-2 | 0
traceoldfull | -0.401% | 97 | -2.270% | +0.000% | +8.13% | Union Island, oct03, d1-2 | 0
traceoldoutside | -0.330% | 97 | -1.733% | +0.000% | +1.85% | Union Island, oct03, d1-2 | 0
traceoldweighted | -0.384% | 97 | -2.140% | +0.000% | +6.08% | Union Island, oct03, d1-2 | 0
jointmixold | -0.627% | 98 | -3.136% | -0.045% | +2.33% | Union Island, oct03, d1-2 | 0
jointpushold | -0.405% | 98 | -1.802% | -0.044% | +2.05% | Old R at Tracy Wildlife Association, sep03, d14 | 0
jointtraceold | -0.475% | 98 | -2.147% | -0.044% | +2.05% | Old R at Tracy Wildlife Association, sep03, d14 | 0

## Single-input checks

Each comparison varies one of 34 channels. We separately remove the estimate, increase or decrease the earlier measurements 3%, and repeat without the most recent observation. Holding and the observed targets remain unchanged. The restart has a separate set of checks. Its position and history tests concern the water supplied to other sites.

Point method | Passed | Worst increase | Prior comparison
---|---:|---:|---
mixoldoutside | 135/136 | +7.31% | Same transport calculation
pusholdoutside | 136/136 | +3.89% | Same transport calculation
traceoldoutside | 136/136 | +4.02% | Same transport calculation

See [individual effects](point-stress-summary.json), [decomposition](hold-attribution.json), [initial water](renewal-fit.json), [frozen sensor tests](robust-high-low-summary.json) and the [study decisions](README.md).
