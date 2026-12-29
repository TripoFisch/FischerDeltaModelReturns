# Independent checks and full replay

These five studies were registered on December 29, 2026. The plans and source hashes are frozen alongside each calculation. The first flume and field screens preceded the moving-bank and shoal follow-ups. Those follow-ups reuse the earlier data and are not blind. None evaluated issued forecasts. The source revision for the earlier studies was `ff65dbf725efdc0de619ea33758be256a3dae82b`.

## Public paths

With Python 3.13, run these commands from a checkout of this directory. Keep assertions enabled. The first command uses only the Python standard library. The second needs NumPy and the neighboring Fischer experiment at its original repository path. Neither needs network access, an operational solver or a field archive.

```sh
python -B quickcheck.py
python -B lab_public.py
```

[Public summary audit](checks.txt) checks frozen methods, water and label identities, stored age and net passage calculations, pass flags, paired effects and laboratory summaries. [Laboratory replay](public-checks.txt) recomputes first-to-last pulse scores on both time grids from the published curves, then rechecks both shorter 3400 transfers. The latter deliberately does not check or regenerate the field data.

## Full replay in clean scratch

The private six water histories must already exist. Their exact SHA-256 identities and those of all public donor files are in [inputs.json](inputs.json). Reconstruct the water histories, when authorized, following the [earlier field study](../bay_reaches_20261229/reproduce.md) original arm and the prerequisite source archives. A fresh NPZ can have a different byte identity even if arrays match. The frozen scripts stop on a different file. Do not override a digest to make it pass. In that case the proper procedure is a new independent study checking the arrays and controls. The public reports remain checkable without this material.

Set ROOT to a checkout and STUDY to this experiment folder. Use a clean LF checkout. Set ST to an empty scratch directory named sherman, beside a directory named bay containing the six original NPZ files. These are *-original-water.npz only. The offline reference run used Debian, g++ 14.2, Python 3.13.5, NumPy 2.5.5 and one CPU with a 3 GiB memory limit. Use separate scratch, avoid writes to shared data and keep raw inputs out of Git.

```sh
set -eu
export ST OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir "$ST/out" "$ST/evidence"
cd "$ST/out"
cp "$STUDY"/*.py "$STUDY"/*.sha256 "$STUDY"/*-plan.md "$STUDY"/inputs.json "$STUDY"/residence.cpp.txt .
python - "$ROOT" "$ST/evidence" <<'PY'
from pathlib import Path
from shutil import copyfile
import json,sys
for p in json.loads(Path("inputs.json").read_text())["public_inputs"]:
    copyfile(Path(sys.argv[1])/p, Path(sys.argv[2])/Path(p).name)
PY
export PYTHONPATH="$ST/out:$ST/evidence"
g++ -std=c++17 -O3 -Wall -Wextra -Werror -x c++ residence.cpp.txt -o "$ST/route"
python geometry.py
python pulse.py
python pathways.py
python shoal.py
python moving.py
python quickcheck.py
```

Each plan and code snapshot was hashed before its numerical run. Derived steps also check the earlier report bytes. On a different platform last-bit numerical differences can prevent exact reproduction of a dependent study. Use the archived outputs and the public audit to examine those differences. The source checksums include any reused static imagery summaries, even in steps that do not analyze them. Full calculations never make HTTP requests. Ruff 0.17.6 checked all Python files. The first public-only replay attempt resolved a geometry lookup under an absent scratch directory. Redirecting that read to the checked public Fischer directory reproduced the original outputs without changing either calculation. A loop-variable binding warning before the residence freeze was corrected before running the calculation.

## Field methods

[Original route support](../bay_reaches_20261229/habitat.json) records the Sentinel-2 acquisitions on August 1 and 18, 2025. The DWR Delta terrain is the March 12, 2025 grid at 10 m. The static evidence is independent of the water replays. The exact data sources and conditions are in the [original imagery audit](../bay_reaches_20261229/reproduce.md). The grid is descriptive. No field elevation is translated into hydraulic depth.

[Water ledger](geometry.py) uses 300 s signed end volumes. Each exterior node has one face. Force the volume change in each of ten reaches and zero imbalance at each of five internal junctions by minimum Euclidean correction. Check the earlier unrounded net rates, absolute volume excursions and initial volume independently. Dates in 2026 are August 19, September 3, October 3 and 18, November 2, all 08 UTC for 336 h, and November 19 at 12 UTC for 332 h. These are established development windows. No held-out station or protected forecast datum was opened.

The two optical flags require a positive normalized water index on less than 60% of the axis in both scenes together, plus a 90th-percentile terrain height above zero. Write f for one minus the persistent positive fraction on those flagged axes, zero otherwise. With Vmin and Vmax defined separately within each window, the fixed partition is f(Vmax − Vmin)V/Vmax. The dynamic partition is f(V − Vmin). The geometry plan's span refers to the observed range inside the case, with no annual data. Both use future extrema and are retrospective bounds. The most permissive limit is V − Vmin. Store and mobile water always sum to V.

[Router](residence.cpp.txt) and [passage driver](pathways.py) use equal water per cell and linearly interpolated internal face volumes. A substep removes at most two thirds of the smaller adjacent-time mobile volume, counting new storage as withdrawal. Each signed donor flux carries all six label concentrations and their first moments of entry time. Internal junctions mix instantly. The external input timestamp is the substep midpoint. Exit age is that midpoint minus entry time. Initial ages are elapsed time since launch only. Reports have sinks as rows, sources as columns. The stored label `fresh_retained_h` means the mean age of all post-launch entries still inside, regardless of salt content.

Newly wetted storage takes local mobile concentration. Release takes the previously mixed concentration or pops the most recently deposited parcels, retaining their ages. After volume transfer, concentration differences decay by exp(−dt/T) in the mixed alternatives. T is 12.420601 hours divided by 2π for the reference, one quarter or four times that value for alternatives. That illustration is independent of the flume estimate. Passive and ordered variants have no extra exchange. Tiny negative roundoff is retained. [Diagnostics](residence.json) compare one reach box and 92 and 184 cells. Earlier distributed controls used 86 and 172. Only the single-box result is expected to be identical. The largest difference on a single entry-exit pair in that control was below 4 × 10⁻¹⁴ m³/s.

[Shoal alternatives](shoal.py) use 92, 184 and 368 cells with identical port treatment. The five image transects and six modeled section levels come from [the earlier cross-section survey](../bay_reaches_20261229/widths.json). The added sloping-margin volume at height h equals V(h) − V(0) − L W(0) h. Interpolate this by volume. The ribbon alternative assigns max(0, 1 − Wcap/W) of the capped volume to storage. Wcap comes from the median optical width or the model width at zero. For water above the largest tabulated volume, freeze the side volume at that limit. The unclassified excess stays mobile. The entire-excursion extreme remains a separate sensitivity and does not require a width table. Compare the median signed effect at the two finer spacings against the median absolute refinement effect and the median absolute change in the no-storage control. Report the fully supported dates separately.

## Physical flume methods

The [Fischer lab study](../bay_fischer_lab_20261229/methods.md) preserves original references, instrument limitations and units. Six rough-bank series have measured total concentration histories at both ends. The observations are different injections grouped by distance. Measure shape conditional on the first observed curve, without comparing the dose. Use trapezoid-normalized cumulative curves at last-station sample times. The timing distance integrates their absolute difference in seconds. Preserve the forecast fraction outside that interval. Report signed peak timing errors before aggregating absolute magnitudes. No observation is extrapolated beyond either sampled curve.

[First transfer](pulse.py) uses the lateral diffusivity 0.23 d u*, vertical dispersion 5.93 d u*, and lateral speed variance σ² after subtracting (u*/0.41)², floored at zero. The side area fraction is σ²/(σ² + U²). A bank with relaxation time T has response B = 1/(1 + sT), or the mean response of several banks. For section average M = R C with mobile concentration C and R = 1 − f + fB, transfer across distance x is exp[−2x sR/(U + √(U² + 4K sR))]. The mobile and bank outputs use M/R and BM/R. The steady coefficient is K + U² f T. The first lateral time is (W/π)² divided by lateral diffusivity. The symmetric time is one quarter of that. Some inversions imply negative mobile concentrations and fail.

[Moving-bank transfer](moving.py) imposes equal input concentration across a moving core and bank, allowing two distinct speeds. For bank speed b and mean speed U, f = σ²/[σ² + (U − b)²] and core speed is (U − f b)/(1 − f). The concentration gap relaxes on the symmetric time T. Exchange rates f/T and (1 − f)/T conserve area-weighted mass. The spatial matrix exponential acts on the two equal boundary concentrations with an independent bed clock replacing s by 2s/(1 + √(1 + 4Ks/U²)). The corresponding steady estimate is K + σ²T. The gap and bank response times have different definitions. Each steady reference is compared with its own evolving solution.

Both experiments use a 16,384 s Fourier window at 0.25 and 0.125 s spacing. Compare curves against mass, early-arrival and signed concentration checks before interpreting station scores. The steady laws have no separate bank probe and cannot validate lateral contrast. Neither the first screen nor the follow-up is independent of earlier exploration.
