# Reproduce the tests of a regional salt correction

## Public checks

Use Python 3.11 or later in a clean copy of this folder. No instrument files, numerical packages or model binaries are needed for this part. Leave assertions enabled. Keep the saved evidence unchanged.

```sh
python -B quickcheck.py > checked.txt
diff -u checks.txt checked.txt
```

The audit checks 71 recorded dependencies including repeated checks of shared inputs. Line endings are normalized to LF. The receipts cover the experiment scripts, plans and dependencies listed in each SHA file. The hashes establish file identity, not a third-party timestamp. The audit independently recounts clock overlaps, support, comparisons, means, loss magnitudes and selected reversal tests from the stored summaries. It checks for numerical agreement with the fixed controls in each follow-up. It cannot reconstruct missing raw data from the summaries.

- [Inputs and permissions](inputs.json), [six launch receipts](launches.json), [meter forecast identities](meter.json) and [conditional forecast identities](hydro.json) give path references, clocks, coverage, file and array fingerprints.
- [Scoring](score.py) saves [station results](transfer.json), [earlier cutoffs](cutoff.json) and [daily results](daybook.json). The delay table uses its first-line field names for each compact record. Support and RMS refer to exactly the same clock at each station. Scores for missing alternatives are absent or null. Bias means predicted minus measured. A case is one start at one station. Individual readings have equal weight inside a case and each case has equal weight in a group.
- In [the checks](checks.txt), complete means at least 24 readings, common adds an existing hold, and meter adds a usable local fit. The table labelled train contains the earlier three development starts. The table labelled new contains only the transfer set. MATCH gives strict wins, ties and losses, with a separate count above a 5% difference. Columns after each CHANGE row's reading count are raw, fade, main, half, hold and the main minus fade difference. The broader checks use the fade baseline for regional comparisons, then the frozen full estimator as control for the development follow-ups.
- The station index is zero-based. Indices 2 through 9 are the flagged group, with 5 at Port Chicago and 6 at Collinsville. Remove 7 for the seven paired locations and 4 and 5 as well for the strict subset. These are geographic labels even where no other model is available. A hyphen in the QUAL count means there is no comparison for that entire row.
- Each full window starts 15 minutes after launch. The five-day band covers hours (0,120], week two (168,336], day 14 (312,336], bounded by actual available simulation hours. An isolated hour never gets filled. The November 19 launch only extends through hour 332. Each daily summary needs 24 valid readings per included site and an archived hold. A daily method is listed only if it covers every included site.

## Regenerating the sealed predictions

These steps require access to the original snapshots. Start with the [preceding regional preparation](../bay_channels_20261229/reproduce.md) and [travel study](../bay_depth_travel_20261229/reproduce.md). The prior code revision was [91c11d00](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/91c11d00f5442a68cefbb9db9ae2d5b19077a6e7). The new scripts use only station archives. There is no need to open the separate vertical-profile or competitor packages or run any profile simulations.

Prepare the exact six authorized warm-state metadata and observation archives under the research root, the compiled geometry archive and the named regional observation and model-margin files at their locations in [the index](inputs.json). Original raw measurements may have been revised since collection. A checksum mismatch should stop the run. Keep all original data read-only. Retain the prior single-thread environment with Python 3.13 and NumPy 2.5.5. Set RESEARCH to the isolated scratch root and STUDY to this evidence directory. The following creates a fresh working area.

```sh
set -eu
export VAL="$RESEARCH/src/tools/validation"
export ST="$RESEARCH/build/depth-test"
export C35="$VAL/bay_tide_supply_20261229"
export C36="$VAL/bay_depth_travel_20261229"
export PRIOR="$VAL/bay_forecast_layers_20261229"
export BAY="$VAL/bay_channels_20261229"
export PYTHONPATH="$ST/out:$C36:$C35:$PRIOR:$VAL:$RESEARCH/build/testdeps:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir "$ST" "$ST/out" "$ST/form" "$ST/trace"
cp "$STUDY"/*.py "$STUDY"/*.sha256 "$STUDY"/*.md "$ST/out/"
cd "$ST/out"
ruff check --no-cache --select F,E9 *.py
python launches.py
python frozen.py meter
python frozen.py hydro
python score.py
python collinsville.py
python mechanism.py
python development.py
python transition.py
python late.py
python turn.py
python turns.py
python quickcheck.py > checks.txt
for f in *.json checks.txt
do
  cmp "$f" "$STUDY/$f"
done
```

We repeated this sequence in an empty research directory on Python 3.13.5 and NumPy 2.5.5. All 13 generated JSON files and the audit output were byte-identical to the first run. Ruff checked all 11 scripts and their formatting. For a byte comparison, preserve the original LF line endings on checkout.

Use the same version and build of the numerical libraries to compare exact floating-point digests. A changed receipt is evidence to investigate. Do not replace an original receipt to bypass a mismatch.

## What crossed the forecast boundary?

[Staging](launches.py) digests each complete source archive for identity, reads the verification station names and the simulated trajectory, and extracts only the past section of the measured values from each five-minute archive. It verifies the station permutation, reproduces the earlier development training hashes, and requires non-overlapping target times across all six starts. The last 2,017 five-minute rows through launch provide 673 quarter hours including both endpoints. The hydraulic and gauge archives remain in separate files. For the strict, six-hour and one-day tests we remove the last 1, 24 and 96 quarter hours without adding earlier history or moving the target clocks.

[Prediction](frozen.py) runs twice in separate processes. The local fit may open launch histories only. The second pass can additionally read the hydraulic trajectory, network geometry and prior mask receipt. An audit hook blocked 18 deliberate attempts to open the source observations, original histories and fields during the local pass, and 12 attempts to read original observations and histories during the conditional pass. This checks ordinary file access by these scripts. It does not certify the historical delivery of any measurement. Each call verifies its current training array and seals each separate prediction by contents, including the verification clock. The scoring pass verifies those digests before joining observed values. Earlier study files used by the generator are identified in the launch receipts.

We retain the archived last-value hold, which the earlier [observation study](../bay_franks_20261228/reproduce.md) allowed up to six hours old. The newly computed recent hold allows at most three hours at the chosen cutoff and the exact hold requires a reading at that clock. The meter estimate requires coverage of 126 distinct hours within the previous week, a reading no older than three hours, nonconstant data and full rank. The [station method](../bay_tide_supply_20261229/envelope.py) fits the lunar daily and twice-daily terms combined with the corresponding solar terms at a 0.46 weight. It keeps the smaller of the closing 25-hour residual and the fitted weekly residual at the cutoff when their signs agree. No other fit, hydraulic level or target sample supplies that predictor.

## Reconstructing the physical comparison

The [earlier method](../bay_depth_travel_20261229/README.md) defines graph distance, depth and the wave time scale. We reuse that source. Only the length of the horizon changes for the shorter November simulation. The code checks every nominal main and saline-end result against the original formulation and asserts agreement with earlier station scores on the development dates.

| Field | Inputs and interpretation |
|---|---|
| base, fade, steady | Raw reconstructed conductance, plus either a fading or persistent level correction. Compare the preceding 100 readings with the first 100 simulated values on corresponding cycle indices, using 75 or more valid pairs. The fading time constant is 120 hours. |
| half | Add half the complex astronomical response difference to fade. Fit daily and twice-daily terms with intercept and trend separately to the historical week and the whole simulated trajectory. Add only oscillatory differences. |
| interior | Use half and replace the decay time between two contrasting neighbors by the sum of two internal wave delays. |
| flat | Use half and retain a fraction of the level adjustment only at the saline end. |
| main | Combine interior and saline end, which apply to disjoint locations. Clip at zero after level adjustment and again after the harmonic correction. |
| signal | Use the interior time only with appreciable prior tidal amplitude and simulated variation. Keep the end treatment. |
| ramp | Copy the matched earlier ramp error where supplied. No new trajectory is implied. |

On the channel network find the nearest eligible fresher and saltier neighbors within 22.36 km. The difference in previous 25-hour means must exceed 5 µS/cm and 3% of their sum. For each path of length L with sections of length d and depth h, the effective depth is H = (L / Σ(d / √h))². A missing or nonpositive path depth falls back to the 5 m scenario. For contrast D, the idealized two-layer speed is 0.5 √(9.81 × 0.00075 × D × H / 1500). Divide each length by this speed and convert seconds to hours. At a saline end with only the fresher neighbor, retain the ratio of prelaunch astronomical variance to observed variance plus the square of the larger of 5 µS/cm and 3% of the prior mean. Decay the remainder normally. This is an empirical clock for a point estimate. A horizontal gradient does not measure a vertical density contrast. A connected map path does not prove a gate is open.

## Development-only follow-ups

The Collinsville decomposition uses a common support for each time shift. It contrasts average errors over consecutive 25-hour blocks with within-block departures. The three pairs of generator and verifier scripts then test nonlinear tide products and draining storage, alternative estimates of the closing level, and disagreement between the daily and weekly direction of change. They iterate only the fixed October 3, October 18 and November 2 set. Some scripts read the combined score file to extract earlier controls, but the algorithms and follow-up predictions do not use the other starts. All control errors and station counts must reproduce. The transfer scores were excluded from all decisions about those refinements. The 3% sensitivity multiplies earlier measurements, keeping verification readings unchanged.
