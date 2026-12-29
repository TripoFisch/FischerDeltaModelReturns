# Reproducing the salt-memory checks

## Public audit

Use Python 3.11 or later, with assertions enabled, in this study directory. Use the checked-in text files. This first step needs neither raw station readings nor scientific Python packages.

```sh
python -B quickcheck.py > checked.txt
diff -u checks.txt checked.txt
```

The [audit](quickcheck.py) verifies the linked file identities, checks clocks, masks, old comparisons and square-error decompositions, and recomputes rollups from the published rows. The [saved output](checks.txt) includes adverse cases, dates removed one at a time and versions of the inputs with delays or changes. SHA-256 here checks file identity, with line endings normalized. It does not establish when the agency published data or authenticate the time an experiment was registered.

## Reconstructing the forecasts

Read the [input catalogue](inputs.json). Use [the base revision](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/51a9632a2dc45e39ad95508689fe977878f4652a) at RESEARCH/src and point STUDY at the present directory. The full calculation requires the previous research snapshots. A reader without them can still run the public audit.

For the seven first-of-month starts, supply only the 63 historical snapshots matching the [2017 and 2022 receipts](../bay_reaches_20261229/gauge-records.json) and [2018 and 2023 receipts](../bay_reaches_20261229/confirm-records.json). Use the scope in inputs.json. Put the matching JSON files in ST/files using their base names before running collect.py. An existing private research archive with the expected digest is an alternative. The reader only copies named members from that archive. Historical snapshots can differ from fresh downloads. A digest mismatch halts the run.

For 2026 use only the [six earlier launches](../bay_depth_test_20261229/inputs.json) and original hashes in [the station receipts](../bay_depth_test_20261229/launches.json). Follow the [previous calendar preparation](../bay_depth_test_20261229/reproduce.md) for data placement. No new full solver run, geometry, discharge, pressure, profile, gate or competitor packages are required. Original files remain outside the study. Require the same archived names and clocks in both station and hydraulic inputs.

The full replay uses LF-terminated sources, Python 3.13.5 and NumPy 2.5.5, with previous validation modules on the import path. It runs offline. Use a fresh directory, one CPU and at most 3 GiB for the numerical work.

```sh
set -eu
export VAL="$RESEARCH/src/tools/validation"
export OLD="$VAL/bay_reaches_20261229" ST="$RESEARCH/build/tide-memory"
export PRIOR="$VAL/bay_forecast_layers_20261229" WAKE="$VAL/bay_wake_transport_20261229"
export BAY="$VAL/bay_channels_20261229" C35="$VAL/bay_tide_supply_20261229"
export C36="$VAL/bay_depth_travel_20261229" C37="$VAL/bay_depth_test_20261229"
export C38="$VAL/bay_depth_supply_20261229" C39="$VAL/bay_front_cadence_20261229"
export PYTHONPATH="$ST/out:$C39:$C38:$C37:$C36:$C35:$PRIOR:$VAL:$RESEARCH/build/testdeps:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir "$ST" "$ST/out" "$ST/files" "$ST/form" "$ST/proof" "$ST/trace" "$ST/work"
cp "$STUDY"/*.py "$STUDY"/*.sha256 "$STUDY"/*.md "$ST/out/"
cd "$ST/out"
ruff check --no-cache --select F,E9 *.py
ruff format --check *.py
# Stage named matching snapshots in "$ST/files" here if using that option.
python collect.py
python stationfit.py
python match.py
python bands.py calibrate
python bands.py evaluate
python agreement.py agreement
python agreement.py conditional
python augment.py
python withdraw.py construct
python withdraw.py evaluate
python mixture.py previous
python mixture.py evaluate
python scales.py form
python scales.py calibrate
python scales.py evaluate
python handover.py clock
python handover.py split
python handover.py evaluate
python quickcheck.py > checks.txt
for f in *.json *.sha256 checks.txt
do
  cmp "$f" "$STUDY/$f"
done
```

## Files and clocks

- [collect.py](collect.py) verifies the supplied snapshots and writes separate history and target files. [archive.json](archive.json) contains masks and identity summaries. The seven first-of-month cases use positive, unflagged, aligned event readings. The six 2026 histories use the earlier accepted arrays with a 7-day window ending at launch. An earlier launch's verification can enter a later history only if the reading time is now in the past. The latest finite value for that time wins. [withdraw.py](withdraw.py) tests the stricter alternative.
- [stationfit.py](stationfit.py) calls the preceding [tide fit](../bay_front_cadence_20261229/clockfit.py) and [long harmonics](../bay_front_cadence_20261229/horizon.py). Each launch reads only its own history within the research root, plus writable output space. The read guard rejects attempts to open the target, old scorecard and raw archive. [fitted.json](fitted.json) stores forecast digests before [match.py](match.py) reads targets. The separate alternatives scripts repeat these controls within their own roles. This is protection against accidental input contamination. It does not turn a study of archived data into issued forecasts.
- [bands.py](bands.py) builds historical intervals for days 1–14. [scales.py](scales.py) tests other scale estimates. Both fit only the four earlier starts. Each paired day contributes unit mass to the empirical distribution, divided equally among that day's valid readings. The limits are the first signed errors whose cumulative mass reaches 10% and 90%. No lower limit is clipped at zero. These are diagnostic statistical intervals.
- [agreement.py](agreement.py) first freezes local forecasts. A second pass adds the verified hydraulic field and the [original correction](../bay_depth_travel_20261229/partition.py). [augment.py](augment.py) joins measured values. [mixture.py](mixture.py) restores the earlier point estimator, verifies the full numeric digest against [the older calculation](../bay_depth_test_20261229/meter.json) and checks old [midpoint errors](../bay_depth_travel_20261229/partition.json) against exactly matched rows. [handover.py](handover.py) independently seals a late change in the station equation, then its hydraulic pairing.
- [paired.json](paired.json) records all station bands with at least 24 accepted readings. The key is case, zero-based index and band. Match indices to the ordered list in archive.json. In this table dense means both weeks permit restoration and the latest week passes dense coverage. Full means at least 80% of targets within that band. In [expanded.json](expanded.json), the dense and hourly forecasts include the direct-week fallback where their own latest-week quality test passes. Compare only the same clocks and methods with numeric predictions. Missing keys represent no estimate.
- An issue includes its own reading. Forecast quarter hours start 15 minutes later. The bands in hours are (0,120], (120,336], (168,336], (312,336] and (0,336], truncated at hour 332 on November 19. The partial day has 80 calendar slots. A station with 80% coverage one week can fail on another. There is no filling of missing targets. All held readings in a comparison use that comparison's timestamps.

## Reading the audit

The full repeated computation in a clean working directory reproduced 19 numerical JSON files, 28 receipts and checks.txt byte for byte. The run used a single thread. Ruff's format check and the F and E9 rules passed for all eleven scripts. The earlier attempt to load the new percentile table omitted the .json suffix. Correcting that path left the fitted limits unchanged. The later audit also reproduces every original pooled interval on the common 4,956 station days.

The audit checks 57 file references, including repeated references in the freeze receipts. Keep all receipt files and the registered plans beside the numeric evidence. The [summary](README.md) presents the main comparisons in words. Use the following guide for the additional rows in checks.txt.

### Station estimates

- **Early** refers to four starts in 2017–18. **Calendar** refers to April 2022 and April and September 2023. **Recent** refers to six 2026 starts. These are CDEC station windows. The historical transfer was distinct from any acoustic profile campaign. The focal group contains zero-based indices 2–9. Where Port Chicago is listed separately, focal excludes index 5. Outside means the other 35 positions.
- **Methods** lines list prediction name, mean station RMS error, then pairs of counts against each control named in the header. The first count is strictly lower errors. The second is errors more than 5% higher. Ties and smaller losses are in neither count. Rows use six-decimal evidence. Changes in a reported last digit can be rounding.
- **Group** columns after the count are hold, wide, compound, direct, fade, span and retained, then wins of fade over hold and wide. **Decisions** shows sample size, suppression count, turning count, number with two earlier usable 25-hour blocks, number with two supported weekly backtests, and largest change in level offset when comparing at the correct phase.
- **Omission** gives the number of possible exclusions, the number yielding a smaller mean, then smallest and largest remaining differences and the identities left out. The paired unit stays the station start. These repeated omissions are sensitivity tests. They do not estimate confidence limits.
- **Challenge** shows the matched size, nominal fade mean, then perturbed hold, wide, compound, fade, span, retained, turn, test2, test3 and phase errors followed by wins of perturbed fade over holding. The sensitivity file's header lists all alternatives. Omit, six and day end the input one quarter, six hours and one day earlier. The target times are fixed. Low and high multiply historical levels by 0.97 and 1.03. Last changes only the final usable reading by 30%. UTC7 slides both projected and historical timestamps one hour earlier without moving readings between quarters. Vintage uses the first available finite record for a duplicate timestamp.
- **Extension** shows size and number using the fallback, then mean errors for holding, direct tide and the extended transition with four fallback choices. They are the direct tide, the simpler tide, holding and a midpoint with holding. The final two counts compare the first choice against direct throughout and against holding.
- **Withdrawal** counts starts before and after the alternative input masks and their intersection. It gives matched original, changed and changed-hold mean errors, followed by wins of the changed estimate over the original. Latest removes superseded weekly records even where a reading disappears. Seven also drops history before the most recent seven days. P0 through P3 are the four artificial hourly sampling phases, applied to the longer latest-only histories. The entire verification grid remains untouched.

### What the equations mean

The local tide uses the [astronomical basis](../bay_depth_travel_20261229/admittance.py) with a mean and trend in the fit. Basic estimates use the real and imaginary parts of the two main terms. The direct weekly estimate also uses their product and the square of the second term. Its future level comes from the mean residual in the last 100 quarters after removing the periodic contribution. No fitted linear trend is projected into the future.

Write B for the older week's basic estimate at forecast times, D for the mean of the available last 100 readings less the corresponding first 100 values of B, E for half the difference between the latest product wave and the product wave fitted to B, and w for exp(−hours / 120). The recent estimate is max(0, B + wD) + E, bounded to 1–60,000 µS/cm. The transition is w times this recent estimate plus (1 − w) times the longer control. B is bounded before the operation. The original D expression intentionally matches the preceding experiment. The phase alternative uses B evaluated at the actual closing observation times. Computing the wave of an earlier projection requires no future observations.

The longer control uses four tidal frequencies fitted to the last 21 days when available, otherwise seven. It uses nine frequencies for the projected tide if a 28-day fit is supported. It shrinks the projected estimate toward the last reading by the fraction of variance explained by the shorter fit. Time slots are preserved when history is missing. For detailed eligibility and the harmonic periods use [horizon.py](../bay_front_cadence_20261229/horizon.py).

Both strict and hourly estimates need a nonconstant latest week covering at least 126 distinct hours, a last observation no more than three hours old, and full rank. The strict method requires at least 90% of the last 672 quarters and 90 of the last 100, with at least one reading in the last 12. The hourly alternative uses 20 of the last 25 hours, readings in both edge blocks and gaps no longer than three hours. The older week must pass the 126-hour, nonconstant and recency tests for restoration. No history is padded with new values.

The product wave's influence is isolated by comparing with the level-only alternative. The retained level keeps D inside the short estimate without its extra w factor. Suppression uses the larger of 5 µS/cm, 3% of the closing mean or the observed 25-hour maximum minus minimum. Turning is an opposite sign for successive changes across three adjacent 25-hour means. Tests 2 and 3 use the reciprocal mean squared errors of two previous seven-day forecasts, with a squared floor at 5 µS/cm or 3% of the closing mean. Where either prior test lacks support, the original transition remains.

### Hydraulic calculations and intervals

- **Hydraulic** lines list the band, measurement gate, station gate, fallback policy, locations, sample size and RMS array. The array order is held, archived hold, raw hydraulic, corrected hydraulic, direct tide, selected station estimate, full/half/reversed modeled level change, corrected level only, corrected tide only, midpoint, median and QUAL where available. For this diagnosis the centered 100-step mean uses a full block, shifted inside forecast support at the ends. A future model point can enter the smoothing window. No future observation enters a predictor.
- **Mix** arrays give hold, archived hold, raw replay, corrected replay, earlier station estimate, earlier midpoint, current station estimate, weekly midpoint, new midpoint, average of the weekly and new midpoints, and three-way average. The last column includes QUAL where available. Paired counts compare the new midpoint with corrected replay, earlier midpoint, weekly midpoint, holding and QUAL when present. Initial covers October 3 and 18 and November 2. Other covers August 19, September 3 and November 19. **All** arrays include fallback to the corrected replay on unsupported gauges, in order archived hold, raw, corrected, old with fallback and new with fallback.
- **Handoff** arrays give holding, continued transition, direct weekly, 25-hour smooth change, abrupt change, 120-hour smooth change, equal weights and reversed order, followed by QUAL where present. Counts compare the 25-hour option against holding, continued transition, direct weekly and QUAL as applicable. Clock indicates a station estimate alone. Split indicates a midpoint with the corrected hydraulic field.
- **Interval** arrays show percent covered, percent below, percent above, mean width and interval score. The score is width plus ten times the distance outside the nearer limit for a miss. Pooled, seasonal, constant absolute and fixed normal limits are listed first for the transition and then for holding. **Scale** follows the order in coverage.json. Raw is the prior weekly variation, product and basic are standard deviations after removing fitted waves, daily is the absolute difference between the last two daily means and geometric combines the gauge and regional median scales. Difference adds daily RMS disagreement between components in quadrature. Deviation uses mean absolute deviation. The floor is the larger of 5 µS/cm and 3% of the previous weekly mean. It is a sensitivity threshold, not a manufacturer's accuracy specification.
