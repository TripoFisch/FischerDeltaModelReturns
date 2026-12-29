# Reproduce the conductivity experiments

Base revision [a175fc1](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/a175fc13f535c891673f08b5001414119d88f102). The scripts in this directory are the experimental changes. All calculations ran offline on the dedicated guest under one CPU and a 3 GiB limit. The full calculation repeated in fresh working directories with Python 3.13.5 and NumPy 2.5.5. The 48 files in [the integrity list](proof.sha256) matched byte for byte. Ruff's F and E9 checks and format check passed across twelve scripts. No model, published product or measurement was edited.

## Public checks without the private time series

Run in this directory from an LF checkout, with assertions enabled. Read the [results summary](README.md) alongside the raw tables. The scripts below use only the standard library. The checksums identify the files. They cannot authenticate the historical arrival of a measurement or the registration time of an idea.

```sh
set -eu
sha256sum -c proof.sha256
python -B audit41.py | diff -u results.txt -
python -B compare41.py | diff -u followup.txt -
python -B challenge41.py | diff -u challenge.txt -
python -B pulsecheck41.py | diff -u pulses.txt -
```

The overview and four saved audits describe the measurements. Rows marked as a win, loss and loss over 5% compare strictly smaller and larger errors beyond a rounding tolerance of 0.00001. The last count overlaps the loss count. Numeric blocks follow the column order printed above them. Results round only for display. Calendar groups and case codes are in [inputs.json](inputs.json).

## Archive and cutoff

Use the preceding [input catalogue](../bay_tide_memory_20261229/inputs.json) and [replay guide](../bay_tide_memory_20261229/reproduce.md) to recover the exact station arrays. The earlier study specifies CDEC sensor 100 source receipts, station order, earlier simulation files, the three supported historical QUAL comparisons and the reporter clock caveats. No USGS profile data, gate transfer sets, new seasons or network access enter these experiments. The archives remain private. A fresh download could differ. Verify against the supplied content hashes including array names, order and bytes.

Let RESEARCH contain src at the base commit. Point TM at the earlier salt-memory scratch containing work, trace and proof. Only named outputs from those three folders are used. STUDY is the absolute path to this study. Set ST to an unused private directory outside both source trees. Use the working shell below. Each Python process exits before another opens the next class of evidence.

```sh
set -eu
export RESEARCH TM ST
export VAL="$RESEARCH/src/tools/validation" OLD="$RESEARCH/src/tools/validation/bay_reaches_20261229"
export PRIOR="$VAL/bay_forecast_layers_20261229" WAKE="$VAL/bay_wake_transport_20261229"
export BAY="$VAL/bay_channels_20261229" C35="$VAL/bay_tide_supply_20261229"
export C36="$VAL/bay_depth_travel_20261229" C37="$VAL/bay_depth_test_20261229"
export C38="$VAL/bay_depth_supply_20261229" C39="$VAL/bay_front_cadence_20261229"
export C40="$VAL/bay_tide_memory_20261229"
export PYTHONPATH="$ST/out:$C40:$C39:$C38:$C37:$C36:$C35:$PRIOR:$VAL:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir "$ST" "$ST/out" "$ST/trace" "$ST/cards"
cp "$STUDY"/*.py "$ST/out/"
cd "$ST/out"
python window41.py inputs
python window41.py sealed
python window41.py mixed
sha256sum inputs.json sealed.json mixed.json window41.py > point.sha256
python width41.py train
sha256sum width41.py range.json point.sha256 > bounds.sha256
python scores41.py
python width41.py score
sha256sum scores.csv timing.csv bands.csv scores41.py > labels.sha256
python audit41.py > results.txt
python join41.py split
python join41.py forecast
python join41.py pair
sha256sum join41.py earlier.json join.json blend.json > join.sha256
python join41.py check
wc -lc joined.csv join.json
python seq41.py units
for c in 2022-04-01 2023-04-01 2023-09-01 aug19 sep03 oct03 oct18 nov02 nov19; do python seq41.py train "$c"; done
python seq41.py seal
sha256sum seq41.py units.json sequential.json > seq.sha256
python seq41.py score
wc -lc reliability.csv sequential.json
sha256sum joined.csv reliability.csv audit41.py compare41.py > measure.sha256
python compare41.py > followup.txt
python gaps41.py predict
sha256sum gaps41.py gaps.json > gaps.sha256
python gaps41.py score
wc -lc gaps.csv jumps.csv
for c in 2022-04-01 2023-04-01 2023-09-01 aug19 sep03 oct03 oct18 nov02 nov19;do python regime41.py fit "$c";done
python regime41.py save
sha256sum regime41.py regime.json > group.sha256
python regime41.py evaluate
wc -lc groups.csv
sha256sum gaps.csv jumps.csv groups.csv challenge41.py > check.sha256
python challenge41.py > challenge.txt
python pulse41.py freeze
sha256sum pulse41.py pulse.json > pulse.sha256
python pulse41.py score
wc -lc pulse*.json
sha256sum pulse-check.json pulsecheck41.py > pulse-label.sha256
python pulsecheck41.py > pulses.txt
sha256sum -c "$STUDY/proof.sha256"
```

We stopped an initial pulse calculation at its control assertion. Truncating the predicted wave to seven days before centering it changed the last 48 slots. We kept the full forecast clock through centering and cropped only the final score. The corrected reconstruction checks every earlier control. In the repeat run a wrapper omitted the final pulse stage. We completed that stage in the same isolated repeat directory before comparing the entire inventory. No scoring rule changed.

## First comparisons

- [window41.py](window41.py) uses the earlier [weekly forecast code](../bay_front_cadence_20261229/clockfit.py), [station fit](../bay_tide_memory_20261229/stationfit.py) and [smooth transition](../bay_tide_memory_20261229/handover.py). All historical arrays end at issue, 900 seconds before the first verification time. The 2026 issue at November 19 was 12:00 UTC. Other starts use 08:00 UTC. A fixed event clock interpretation does not establish the provider's exact reporting latency. The input handoff keeps only dates, groups, counts of expected times, station codes and digests. The previous file-access guard rejects opening the matching measurements and paired scores during prediction. Conditional mixtures are frozen separately.
- Latest-week eligibility requires 90% of 672 slots and 90 of the latest 100, 126 hours represented, nonconstant readings, recency and rank. Missing older history preserves the weekly fallback. The PCT code denotes Port Chicago. The main dense sample is larger than the earlier strict sample that also required a usable older week. Do not compare their averages as if cases were identical.
- Echo compares the 24-hour span centered 360 hours before each future instant. The local mean needs 78 of 97 samples. Missing support gives the original estimate. The guarded weight equals half the clipped ratio of twice the inner product of the earlier and closing 50-hour residuals to their combined squared magnitudes. Require 160 paired samples. The 348-hour and deliberately displaced 366-hour controls test whether time alignment matters. A 15-day interval is an approximate recurrence. Other constituents, river flow, wind and salinity conditions can still differ.
- Lag uses two adjacent 25-hour blocks ending at issue after a 118-hour fit with at least 360 readings. For each block choose the signed offset on the 15-minute grid between minus and plus 120 minutes with the smallest centered squared error, then average the two offsets. Positive samples a later point in the predicted tide, advancing a feature. The multiplier decays as exp(−lead hours / 120). The latest block alone can support the last-only alternative. The main lag requires both blocks. The strict variant allows at most two slots of disagreement. Linear interpolation at the end holds the last predicted value. The estimator never uses an observation after launch.
- [scores41.py](scores41.py) verifies target clocks, earlier controls, forecast hashes and observation counts. [scores.csv](scores.csv) records available counts even below 80%. Values are omitted below 24 points or without predictive support. [timing.csv](timing.csv) uses 100-slot blocks with eight forecast slots of lag search on either side, starting at slot nine. Blocks require 80 observations and an observed standard deviation of at least the larger of 5 µS/cm and 3% of the block mean. These are sensitivity choices, not a sensor specification. Flat estimates are reported separately. Details in [results.txt](results.txt) give absolute and signed mean minutes, percent within one hour and percent at the search boundary. Blocks are correlated.
- A corrected historical replay and station calculation are averaged equally in mix_smooth. To separate slow level and fast wave, mix_gauge, mix_quarter and mix_model keep the same average level and assign 0%, 25% or 100% of the short wave to hydraulics. The centered 97-slot mean of a forecast can include later simulated points. No later measured values enter it. The existing correction and DSM2 QUAL values come from the [earlier matched procedure](../bay_tide_memory_20261229/match.py) and [station crosswalk](../bay_depth_test_20261229/launches.json). The core subset excludes PCT and PPT. No issued agency product is inferred.

## Follow-up comparisons

- [join41.py](join41.py) separates the final seven days of each old history, and the new forecast reads only the preceding 22 days. The [earlier clocks](earlier.json) specify every pseudo-launch. Missing older dates remain NaN. The old and new controls and cutoff times are checked against [join.json](join.json) and [joined.csv](joined.csv). The joined method moves the tide before blending in the earlier trace. The mean method splits weight equally between guarded echo and damped lag. Quarter uses an extra 15 minutes of delay, both takes the smaller of two agreement estimates, and departure adds the observed high-frequency difference from a backward projection of a week of astronomy. The omission lines in [followup.txt](followup.txt) show minimum and maximum mean reduction after dropping one site or one date, then the largest loss and gain. These omission tests compare joined against smooth, and their respective hydraulic midpoints.
- [gaps41.py](gaps41.py) tests artificial motion in the extra correction. The two- and six-hour tapers drop to zero on the nearest valid sample before and after an outage. Tri convolves with two seven-point moving averages, effectively a three-hour span. Wave projects onto the two daily harmonics of a 25-hour cycle using 100 points. Missing corrections contribute zero. Edge values are extended at the forecast ends. [jumps.csv](jumps.csv) gives maximum quarter-hour change at outages and anywhere, after clipping, for each station. Stress masks four consecutive observations in the earlier trace every 100 quarters. [gaps.csv](gaps.csv) scores only supported rows in the original masks. [challenge.txt](challenge.txt) reports peaks and scores in the declared method order.
- [pulse41.py](pulse41.py) screens earlier readings for a large isolated pulse with two similar neighbors. This influences only the analog signal, leaving the baseline and agreement fixed. The screen uses six times the larger of the neighbor tolerance and the median absolute quarter-hour change in the latest week. [pulse.json](pulse.json) records hypothetical pulse counts, peak contributions and the earlier timestamp pair with the largest change. The normalized context is the largest absolute step among four nearby readings divided by the larger of 5 and the typical quarter-hour change. [pulse-check.json](pulse-check.json) contains the changed rows only. [pulsecheck41.py](pulsecheck41.py) reconstructs unchanged cases from the joint and triangular controls. A simultaneous change between sites or a rapid change within a tide can be genuine. This test does not infer the cause.

## Reading the interval scores

Each qualifying day supplies one unit of weight split among its observed quarters. Nominal coverage is 80%. For measured value y and limits L and U the proper interval score is U − L + 10 max(0, L − y, y − U). A smaller score is better. These are pointwise intervals, not a guarantee about a whole trajectory.

- [width41.py](width41.py) uses the earlier [weighted percentiles](../bay_tide_memory_20261229/bands.py). Weekly scale is the largest of previous weekly standard deviation, 5 and 3% of its mean. Daily adds in quadrature the RMS change in earlier 25-hour block means at each lead in blocks, requiring four valid differences. Otherwise daily equals weekly. Root uses the larger of the same floor and the square root of five times the mean. Pooled averages local and regional normalized weekly limits if two or more local examples exist. [bands.csv](bands.csv) lists low and high miss counts, widths and mean scores. The initial limits allow signed endpoints.
- [seq41.py](seq41.py) admits only whole earlier verification windows ending by issue minus 24 hours. [sequential.json](sequential.json) lists the eligible launches, cutoffs and earlier samples. Four and fourday keep the four most recent qualifying starts. Short caps the block lag at two within the latest six blocks. Ten adds 10% of the weekly mean in quadrature to the weekly scale. [reliability.csv](reliability.csv) uses identical day masks to the fixed smooth forecast.
- [regime41.py](regime41.py) compares stations using the earlier weekly level and the ratio of weekly standard deviation to level. Split medians are computed anew from earlier launches only. Each group needs ten examples per lead. Clip truncates the existing concentration interval at zero. Pool averages four-group and pooled limits. Log uses quantiles of log(measurement / prediction). [groups.csv](groups.csv) contains means weighted by the indicated count of accepted days. Each row separates date, low/high level, low/high variability, Port Chicago and days 1–5, 6–13 or 14. No new interval qualifies for operational use.
