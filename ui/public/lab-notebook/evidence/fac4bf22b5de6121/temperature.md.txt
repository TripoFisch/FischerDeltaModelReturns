# A daily temperature boundary at Bonneville

Use the same 21 adult-count files, [source attribution](protocol.md)
and timestamps. These are daily project temperatures (TempC) at one dam.
This study cannot provide temperature at Buoy 10 or anywhere else.
No temperature or count prediction is an issued forecast. End-of-season
records may have been revised. Keep them outside operational scores.

For each date in April–May and August 1–November 15 of 2015–25, compare
a 14-day prediction made with an assumed three-day reporting delay against
the later daily temperature. Keep a block only if the nine preceding days
and all 14 targets are in this evaluation window. Require finite readings
between 0 and 35 °C, unique dates and complete temperatures for these
23 days. Include years independently of availability of fish counts.
Use the prior ten calendar years only. Each day of that year's seasonal
curve requires at least eight values. Retain eligible years with at least
80% of the possible 14-day blocks, with the first and last halves shown
separately. Do not impute missing observations. Stop for a run and period
with fewer than four eligible years. Fit or tune nothing on target years.

Benchmark last available temperature and prior ten-year calendar mean.
The one candidate adds the mean departure from that calendar during the
last three available days to the future calendar temperature, relaxing
exponentially to the calendar level with a fixed 14-day time constant.
At lead 1 the most recent reading is already three days old. Use elapsed
days since then. Evaluate days 1–14 in °C using RMSE, absolute error, bias
and 10th and 90th percentiles of signed error. Also check agreement with
the deployed spring and fall Chinook temperature bands for the same
observed day. Assess the low and high bands individually so that the
most frequent band cannot conceal missed transitions.

Use 2015–19 for the first comparison and 2020–25 as the later check.
Give years equal weight. Separate spring and fall and require at least
5% lower average yearly RMSE on days 1–3 and 8–14 against both controls
in both periods and runs, with no lead more than 5% worse than the better
control and no overall temperature-band agreement loss of over two
percentage points versus the better control in either period or run.
This permits a prospective measurement trial only. No production change,
catch rule, or judgement on an external forecast follows.
