# How to check the tide and cadence trials

## Public audit

Use Python 3.11 or later with assertions enabled. Inside this study folder run

```sh
python -B quickcheck.py > checked.txt
diff -u checks.txt checked.txt
```

The [audit](quickcheck.py) uses only the standard library and files here. It verifies 38 script, plan and data references, including repeats where one stage depends on another, and rebuilds the [comparison tables](checks.txt). Text fingerprints normalize CRLF to LF. A fingerprint identifies file content and cannot independently establish when it was written. The audit checks disjoint target times, earlier history overlaps, forecast receipts, missing records, support and control identities. It also repeats the year, start, station and reporting stress comparisons. Only a complete replay can reconstruct the individual forecasts.

The station indices refer to the zero-based order in [catalog.json](catalog.json). Each row of [review.json](review.json) holds a station, calendar launch and lead band. First includes 96 quarters after launch, five covers 480, week2 covers 673 to 1344, d14 covers 1249 to 1344 and whole includes quarters 1 to 1344. Signed [bias](bias.json) means estimate minus reading. RMS is the square root of the average squared gap over exactly matched finite samples. Each aggregate gives those station RMS values equal weight. The audit derives days 6–14 by subtracting first-five sums of squares from whole-period sums using the recorded five-decimal RMS, subject to roundoff. It never subtracts the two RMS values directly.

Most tables give pair count, mean error for the method, comparison and holding, number of strict wins over the comparison and holding, losses above 105% of the comparison, then median paired difference. CLOCK uses a separate header. The label outer covers indices 0–1 and 10–42, omitting the seven focused stations and Emmaton. Dense and spread subsets require 90% of all quarters and 80% of distinct hours respectively. CLOCK dense denotes all original samples for the matched hourly comparison. Missing predictions are omitted or marked null. Check [gaps](review.json), [receipt details](freeze.json) and [alternate cutoffs](variations.json) before comparing means on different supports. Measurement variation, dependence between stations and shared weather preclude interpreting counts as independent statistical trials.

## Recovering the forecasts

The [source index](inputs.json) identifies the [base revision](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/17a83e937d5fdd7b732e168197863c0315de07a4). Use the complete prior validation tree under RESEARCH/src, and point STUDY at this new directory. The numerical run used Python 3.13.5, NumPy 2.5.5, the preceding [station replay environment](../bay_depth_supply_20261229/reproduce.md), LF sources and one thread. Its full repeat in a new directory reproduced all 13 generated JSON files and the audit output byte for byte. The test ran offline with one CPU and 2 GiB of memory on the research machine.

For [2017](../bay_reaches_20261229/gauge-records.json) and [2018](../bay_reaches_20261229/confirm-records.json) use only April 1 and September 1 in each year, groups 0 through 8. The cited files contain original DWR CDEC URLs, station identifiers, dates, byte counts and SHA-256 digests. Put the matching 36 snapshots into the empty files directory before running catalog.py, or use the existing private archive identified in inputs.json. The latter verifies the archive and copies only the named 36 members. A fresh download can reflect later edits. Stop on a mismatch. For the front experiment only, also supply the earlier [verified geometry](../bay_depth_travel_20261229/paths.py) at RESEARCH/input/extract.zip. No acoustic, solver or gate records are required. A user without these exact snapshots can still do the public audit.

```sh
set -eu
export VAL="$RESEARCH/src/tools/validation"
export OLD="$VAL/bay_reaches_20261229"
export ST="$RESEARCH/build/front-cadence"
export PRIOR="$VAL/bay_forecast_layers_20261229" WAKE="$VAL/bay_wake_transport_20261229"
export BAY="$VAL/bay_channels_20261229" C35="$VAL/bay_tide_supply_20261229"
export C36="$VAL/bay_depth_travel_20261229" C37="$VAL/bay_depth_test_20261229"
export C38="$VAL/bay_depth_supply_20261229"
export PYTHONPATH="$ST/out:$C38:$C37:$C36:$C35:$PRIOR:$VAL:$RESEARCH/build/testdeps:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir "$ST" "$ST/out" "$ST/files" "$ST/form" "$ST/proof" "$ST/trace"
cp "$STUDY"/*.py "$STUDY"/*.sha256 "$STUDY"/*.md "$ST/out/"
cd "$ST/out"
ruff check --no-cache --select F,E9 *.py
ruff format --check *.py
# Stage individual snapshots in "$ST/files" here if using that option.
python catalog.py
python freeze.py
python review.py
python front.py
python compare.py
python horizon.py generate
python horizon.py post
python quickcheck.py > checks.txt
for file in *.json checks.txt
do
    cmp "$file" "$STUDY/$file"
done
```

## Measurement and issue controls

- [Preparation](catalog.py) requires sensor 100, event duration E, the stated gauge, quarter-hour clock and µS/cm units. It reads obsDate with a fixed eight-hour shift to UTC. Only positive finite unflagged readings enter. The version allowing flags matched exactly. Missing reports are never interpolated. No valid duplicate station-clock records are permitted. Every earlier forecast's targets enter the next launch only after becoming historical observations.
- [Forecast generation](freeze.py) takes 15 days and the issue reading with an alternate cutoff 15 minutes, six hours or a day earlier. Changing the cutoff can change station eligibility. COMMONDELAY uses the same 270 complete two-week cases across all challenges. A separate utc7 test moves the entire clock convention one hour earlier. It cannot identify a delay in reporting. Low and high change all input values by ±3%. Last raises only the last reading by 30%. These are stress tests, not calibration bounds. Historical release times and revisions remain unknown.
- During forecasting, Python open hooks deny ordinary reads of the targets, raw snapshot and archive. The [front](front.py) also tests denial of earlier scores. The [long-history forecast](horizon.py) blocks targets and two earlier score files. The hooks guard against accidental reading. They do not confer independent proof of real-time availability. Trace content and exact times must agree with the saved fingerprints before [scoring](review.py), [front and calendar scoring](compare.py) or the final forecast comparison.
- [Hourly sampling](hourly.json) keeps one prelaunch quarter per clock hour. Require at least 126 occupied hours in a week, nonconstant input, a value within three hours, and in the final 25 hours at least 20 hours occupied, both ends covered within three hours and gaps no greater than three hours. The original comparison also requires 75 readings in those 100 quarters. CLOCK considers only four-way matches, which all passed that dense rule. Sparse tests keep the original verification times.

## Definitions

1. [Local tide](clockfit.py) uses daily and twice-daily lunar terms plus 0.46 times the matching solar terms. Fit real and imaginary components, level and linear drift jointly. Retain oscillations only and add the mean of the closing 25-hour residuals. Product includes the daily times twice-daily interaction and the twice-daily square. Cross and square add those terms separately. Long uses two weeks. An explicit check matches prior [products](../bay_depth_supply_20261229/further.py) and [bounded residual control](../bay_tide_supply_20261229/envelope.py). Move applies the change in the last two cycles' lower and upper deciles once, interpolated by the estimated tide and capped by the latest span. Uniform uses the midpoint change. Wrong reverses the first adjustment.
2. Background extrapolates the week immediately preceding the latest seven days. Fade adds the average paired difference between the most recent observed 25 hours and the **synthetic** first 25 hours, requiring 75 paired samples, multiplied by exp(−lead hours / 120). Travel adds half the difference in fitted oscillations between the recent week and the synthetic target series. This name labels a mathematical control only. Compound substitutes both interaction terms in the two fitted responses. Center uses the difference in the midpoints of the 10th and 90th percentiles if the earlier predicted range exceeds 5 µS/cm and 3% of its midpoint. Combined also uses interactions. Robust takes the median paired difference. OneDay and steady use the combined rule with 25-hour decay and no decay. Keep the resulting station estimates between 1 and 60,000 µS/cm.
3. [Front motion](front.json) uses the smaller of the tide-removed closing two-cycle change and the weekly slope per 25 hours when signs agree. A neighbor within 22.36 km in the same direction of change must differ by more than 5 µS/cm and 3% of the sum of levels. Use the closest qualifying path. The exponential time is the larger of traversal at 0.25 m/s and the absolute contrast divided by the earlier rate. [Alternatives](changes.json) test a half response, opposite sign, travel delay, correlated movement, freshening only, attenuation of the tidal amplitude and local-only changes. [Cutoff checks](front-delay.json) and [cycle means](cycles.json) preserve adverse cases. The latter require 75 valid readings in each consecutive 25-hour block. They are descriptive only.
4. The [historical method](../bay_reaches_20261229/confidence.py) weights the tide by the ratio of fitted to total variance. Four multiplies residual variance by four before forming the denominator. Normal uses the earlier basic harmonic fit and recent residual level. Normalfull uses the detailed fit and recent measured mean, with a shorter fallback. Reconstruct the latter only for first-of-month starts. Join the two previous 15-day arrays after verifying all 97 common clocks and samples, then keep 28 days. Use the earlier eligibility checks, seven-day minimum, 90% support, 90 of the latest 100 readings and a reading within the last 12 slots. [The new test](decisions.json) transitions between compound and normalfull according to exp(−lead hours / 120). Slow starts after hour 120, cut changes abruptly then, quick uses 24 hours, half keeps equal weights and reverse swaps the two endpoints. [Paired scores](handoff.json) follow the earlier 80% observed-data threshold.
