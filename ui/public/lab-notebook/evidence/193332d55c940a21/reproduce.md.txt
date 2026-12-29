# Check the Port Chicago supply study

## From the public evidence

Use Python 3.11 or later with assertions enabled and the [previous receipts](../bay_depth_test_20261229/reproduce.md) in the neighboring directory. No raw data or third-party packages are needed for the following audit.

```sh
python -B quickcheck.py > checked.txt
diff -u checks.txt checked.txt
```

The [audit](quickcheck.py) verifies 45 recorded dependencies and output checksums, including repeated checks where one study uses another. It checks the flow clocks, path volumes, support, overlaps with the earlier study and aggregate scores. It rebuilds [checks.txt](checks.txt) using the published summaries. We also ran the audit in an isolated public-evidence directory with the only outside dependencies being the three adjacent launch, meter and hydro receipts. It reproduced the same output. The digests normalize CRLF to LF. They identify recorded files but do not provide independent timestamps or recover the underlying measurements.

- The [paired rows](paired.json) use zero-based station indices and retain the original precision to six decimal places. Each row is one station, start and time band with at least 24 finite target readings. The [probes](probes.json) add the later experiments on identical rows. Join by case, index and band. Missing scores are absent. The [original clock and scale challenges](challenge.json) and [additional challenges](disturb.json) use compact row vectors with an explicit header. A missing value is null.
- Signed bias is estimated minus measured. The score is the square root of the mean squared difference over matching quarter hours, followed by an unweighted mean of those station scores. Wins are strictly smaller errors. A large loss exceeds 1.05 times the reference. A formatted tie may differ before rounding. The common archive mask requires a held reading. Gauge-only comparisons also require a valid prior tide fit. The delay summaries restrict the moving-gauge comparisons to an available recent hold.
- In the check file, matched means the two October launches and November 2. Other means August 19, September 3 and November 19. Only matched has earlier QUAL reference results. Seven includes Bacon Island, Middle River, Prisoners Point, Port Chicago, Collinsville, Antioch and Jersey Point. Strict omits Prisoners Point and Port Chicago because their model positions are uncertain. Eight adds Emmaton to seven. Others covers the remaining 35 physical sites. Not every station qualified on every date.
- The six comparison windows begin 15 minutes after launch. They cover up to 336 hours, with five days ending at 120, week two starting after 168 and day 14 after 312. November 19 starts at 12 UTC and stops at hour 332. The other five launch at 08 UTC. Later histories legitimately include some previously scored hours from earlier starts, as shown in the preceding [launch checks](../bay_depth_test_20261229/launches.json). The target periods never share readings. All six starts were known before this study.

## Regenerating the station estimates

The original study used the [previous revision](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/7d2ad8bfe660f3e9c5b095b9cf7d23e50b2e7735). Use the [source index](inputs.json) and [earlier station replay](../bay_depth_test_20261229/reproduce.md). Prepare only the six authorized 2026 conductance histories, observed arrays, hydraulic margins and compiled geometry. Restore the 12 earlier public USGS files under the research root in `build/bay/discharge`. The [provider receipts](../bay_reaches_20261229/discharge-archive-2026.json) include the download URLs and hashes. [discharge.json](discharge.json) identifies the exact four stations and three files per station used here. The archived values may differ from a new retrieval. Stop if any digest differs. No gate packages or protected acoustic profiles are needed.

Use the earlier numerical environment on an isolated compute host. Set RESEARCH to its research root, STUDY to the new evidence directory and use an empty scratch location. Preserve the earlier files under the preceding revision. The scripts expect Python 3.13.5 and NumPy 2.5.5 for exact byte comparisons, a single numerical thread and LF line endings.

```sh
set -eu
export VAL="$RESEARCH/src/tools/validation"
export ST="$RESEARCH/build/depth-supply"
export PRIOR="$VAL/bay_forecast_layers_20261229"
export C35="$VAL/bay_tide_supply_20261229"
export C36="$VAL/bay_depth_travel_20261229"
export C37="$VAL/bay_depth_test_20261229"
export BAY="$VAL/bay_channels_20261229"
export PYTHONPATH="$ST/out:$C37:$C36:$C35:$PRIOR:$VAL:$RESEARCH/build/testdeps:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir "$ST" "$ST/out" "$ST/form" "$ST/trace"
cp "$STUDY"/*.py "$STUDY"/*.sha256 "$STUDY"/*.md "$ST/out/"
cd "$ST/out"
ruff check --no-cache --select F,E9 *.py
ruff format --check *.py
python "$C37/launches.py"
python "$C37/frozen.py" meter
python "$C37/frozen.py" hydro
for f in launches.json meter.json hydro.json
do
  cmp "$f" "$C37/$f"
done
python discharge.py
python filtering.py
python forecast.py gauge
cp "$ST/trace/gauge.json" gauge.json
python forecast.py hydraulic
python paired.py
python sequence.py
python further.py
python probes.py
python -B quickcheck.py > checks.txt
for f in challenge.json discharge.json disturb.json filtering.json further.json gauge.json hydraulic.json paired.json probes.json sequence.json checks.txt
do
  cmp "$f" "$STUDY/$f"
done
```

An independent repeat in a fresh scratch directory reproduced the 13 generated JSON files, including the three previous receipts, byte for byte. All ten scripts passed Ruff F and E9 and the formatting check. The initial geometry reader expected a scalar width on every channel. It stopped before hydraulic results on a section without that field. The corrected calculation rejects volumes for routes containing a positive-length section without positive width and depth. A separate preparation correction explicitly trims the earlier filter support to seven days, including the oldest observation of the 24-hour delay test.

## What the controls do

**Clock protection.** The [original generator](../bay_depth_test_20261229/frozen.py) separates the earlier seven-day histories from the target observations. Each meter estimate uses the launch reading or cuts the history off 15 minutes, six hours or a day earlier. The actual target times never move. The 3% tests scale the earlier conductance only. Absolute flow clocks stay in UTC. The gauge and hydraulic passes check their input signatures, deliberately try to open forbidden inputs and require denial. The scoring code verifies frozen array fingerprints before using the observations. The [sequence](sequence.py) is a separate diagnostic, never a predictor. The [follow-up predictions](further.py) are restricted to the archived model, historical observations, geometry and prelaunch controls. All hydraulic arms still use a simulated trajectory and may rely on retrospective forcing.

**River supply.** The [four-station background](../bay_outlet_20261229/sources.md) documents the summed, signed discharge at Rio Vista, Threemile Slough, Jersey Point and Dutch Slough. The [data reader](discharge.py) verifies the endpoint, station, statistic, UTC timestamp, unit, record count and digest. Qualified readings and conflicting duplicates are excluded. The 72-hour mean is the fitted constant after removing calculated daily and twice-daily astronomical terms, requiring at least 80% of each channel's quarter hours. The recent minus preceding 72-hour difference drives the rise test. The strict 24, 24 and 25 hour filter requires 290 consecutive readings and lags the end by 36.125 hours. The [gap sensitivity](filtering.py) subtracts the fitted wave, retains 80% or more of the kernel mass and renormalizes the valid residuals. It also tests shorter clocks and a three-station sensitivity. Missing strict pairs remain missing. The primary harmonic fit uses 288 quarter hours. The strict and alternative filters need 290, so 24-hour delay checks that require more than the original week remain unavailable. The original records contain revisions after the nominal issue, so common clocks cannot establish operational availability.

**Water volume.** The [graph calculation](reservoir.py) reconstructs the same station splits, path lengths and channel IDs used by [the earlier travel experiment](../bay_depth_travel_20261229/README.md). Each partial segment contributes width times length times reference depth at its midpoint. This rectangular approximation omits tide-dependent wet area, storage away from the channel and competing flow paths. The graph search stops at 22.36 km. The earlier difference must exceed both 5 µS/cm and 3% of the sum of the two station means.

**Release hypotheses.** At a salty end with a fresher neighbor and no saltier neighbor, the [first forecast](forecast.py) tests damping a positive level offset by exp(−Qt/V), where Q is positive flow change in m³/s, t is elapsed seconds and V is path volume in m³. The slow and fast arms double and halve V. The retained arm releases only the fraction carried beyond regular fading. Wrong uses the opposite sign as a falsification check. Through and earlier use absolute positive flow over the latest or earlier 72 hours. Arrival keeps the offset for one path volume then decreases it linearly to zero over the next volume. Front displaces a fraction 1 − exp(−Qt/V) of the prior salt contrast when outflow rises. These are hypotheses about station levels. They do not conserve or feed tracer mass into the river simulation.

**Two ends of a tide.** Estimate the 10th and 90th percentiles in each of the last two 25-hour observed periods, requiring 75 finite readings per estimate. Use the first simulated cycle to define the corresponding model range. Interpolate between the closing offsets according to each simulated concentration, bounded to the first-cycle range. Require the range to exceed the larger of 5 µS/cm and 3% of its midpoint. The split variants compare fading clocks, omitted harmonic change, the average of both offsets and a reduction only when the recent drift opposes the offset. The gauge-only versions instead project the latest end movements once, within the measured swing. Their uniform variant uses the mean of these two movements.

**Cadence and wave distortion.** [Hourly support](hourly.py) requires the original weekly eligibility, 20 or more represented hours in 25, 45 to 60 minutes median separation, no gap above three hours and support in the first and last three hours. Average the measurements and paired simulated values within each occupied hour before averaging over hours. Keep the original assignments and exact quarter-hour targets. [The extra tide terms](further.py) extend the original complex daily and twice-daily fits with their product and the twice-daily square. Both components, their separate versions and the earlier form include a linear drift when estimating harmonic responses. The station adjustment adds half the fitted oscillatory difference, without extrapolating that drift. The midpoint uses the mean of the two percentile offsets, while the median uses the median of the individual cycle differences. Supported keeps only the offset present across three preceding cycles beyond the regular five-day fade. Equal retains the full offset at salty ends. The components are evaluated on fixed, previously studied starts.
