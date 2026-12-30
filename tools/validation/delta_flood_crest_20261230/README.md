# Peaks at a moving water front

Adding gate motion, smooth-wall resistance and kinetic energy at bed steps reduced mean absolute error in sampled peaks from **21.36 to 17.54 mm** across the three flume beds. Most of the gain came from representing the opening gate. It also increased the mean error in the first wet sample from **0.123 to 0.159 seconds**. The timing regression failed a test we set in advance.

## Scope

This is an offline follow-up to [the first measured wetting comparison](../delta_flood_field_20261230/README.md). We kept the new physics out of the operational model and the native code. Review the [registered protocol](plan.md) and [follow-up controls](jet-plan.md). The experiments use three clear-water flume releases already seen in the first study. There is no independent holdout here.

**Measurement credit.** Foad Vosoughi, Mohammad Reza Nikoo, Gholamreza Rakhshandehroo, Jan Franklin Adamowski, Nasrin Alamdari, Amir H. Gandomi and Malik Al-Wardy (2021), [Mendeley Data, version 3](https://data.mendeley.com/datasets/64sy6w5vkz/3), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We converted the clear-water tables to metres, computed local depths and derived errors. The [source hashes](../delta_flood_field_20261230/sources.json) identify the data, apparatus paper and local equations. The source documents are outside this repository.

[Vosoughi et al., experimental apparatus, pp. 4–8 and 15–16](https://opus.lib.uts.edu.au/bitstream/10453/169093/2/Downstream%20semi-circular%20obstacles%27%20influence%20on%20floods%20arising%20from%20the%20failure%20of%20dams%20with%20different%20levels%20of%20reservoir%20silting.pdf#page=4) describe the 0.30 m wide, nominally 6 m horizontal channel. A 1.52 m long reservoir initially holds 0.30 m of water. The bed downstream is dry. The initial volume is 0.1368 m³. They also report a 4.5 m downstream reach, 0.02 m longer by addition. We retain 6 m total throughout. The rectangular, smooth channel has either a flat base or a full-width semicircular hump of radius 45 or 75 mm centred at x = 2.52 m. All three cases use the same geometry conventions.

Every run matches all 15 recorded instants, from 0.04 through 6 s, at each of 20 positions. Primary errors use all 765 station-times at 17 off-obstacle stations on every bed. The three omitted sites can be obscured by the humps. Secondary scores use all 900 station-times. A wet sample has more than 10 mm of water. Arrival uses the first wet image in the measured series at each of nine downstream positions, with no interpolation of arrival between samples. A sampled peak is the highest of the same 15 depths. The last frames in the published tables can be a second apart. The camera itself acquired 50 frames per second.

## Changes to the equations

We advance depth and discharge per unit width in the same one-dimensional Harten–Lax–van Leer (HLL) solver as in the prior numerical reduction. The [implementation](crest.py) computes the open outlet loss at every step. The comparison uses an initially dry reach, an upstream wall and no supplied water after the start. The reference hydrostatic reconstruction blocks a layer thinner than an upward bed step.

- **Gate**. Open the vertical barrier over 0.12 s using the midpoint of the reported 0.08 to 0.16 s range. Scale the common open flux by the fraction of the larger adjacent depth below the gate lip. The blocked part carries wall reactions on both sides. This approximation does not model the initial jet under the gate.
- **Wall**. Remove momentum at the smooth floor and both glass sides. Use a hydraulic radius of area divided by wetted perimeter and a Darcy friction factor with laminar and smooth turbulent limits. This assumes reference viscosity and steady-flow wall resistance in a transient problem. The protocol specifies the full formula.
- **Head**. Replace the raised-face hydrostatic state with one preserving discharge and energy when feasible. Solve the cubic for depth at the higher elevation, retaining the original subcritical or supercritical branch. Account for the removed momentum flux on the lower side. Fall back to hydrostatic reconstruction when the available head cannot support the discharge. In the combined 10 mm runs, the method used the moving reconstruction on 44,679 of 49,790 active step evaluations for the 45 mm hump and 66,081 of 72,951 for the 75 mm hump. A step evaluation counts one sloping interface in one time step. It is not an independent observation.

The [steady-flow tests](control.py) isolate this reasoning. After 100 steps over a 10 mm rise and fall, the original hydrostatic method had disturbed the two reference depth profiles by as much as 0.96 and 13.59 mm. The moving reconstruction preserved both states to roundoff. The calculations also passed still-water tests with submerged and dry portions of a rise, gate closure and resistance sign tests. Passing a steady test did not guarantee a better moving front.

## Registered comparisons

| Change from original HLL | Depth error, mm | Peak error, mm | Error beyond crest, mm | First wet error, s | Wrong wet labels of 765 |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 15.54 | 21.36 | 11.80 | 0.123 | 23 |
| Gate | 13.77 | 17.93 | 11.75 | 0.159 | 36 |
| Wall | 15.25 | 20.98 | 10.88 | 0.123 | 21 |
| Head | 15.42 | 21.45 | 12.34 | 0.123 | 27 |
| Gate and wall | 13.51 | 17.49 | 10.90 | 0.159 | 34 |
| Gate and head | 13.67 | 17.89 | 12.24 | 0.159 | 40 |
| Wall and head | 15.04 | 21.06 | 11.35 | 0.123 | 25 |
| All three, primary | 13.34 | 17.54 | 11.37 | 0.159 | 38 |

The four sites beyond the crest zone lie at 2.62, 3.52, 4.52 and 5.52 m. Keep the same stations on the flat bed. All 27 first arrivals were paired. The registered three-way case was the only candidate for the primary decision. The other comparisons identify which effects matter. In particular, preserving energy at steps helped the later upstream reflection but hurt the four sites downstream relative to using only gate motion and drag. In that comparison, later upstream depth error declined from 11.75 to 10.82 mm, while the downstream error over all frames rose from 10.90 to 11.37 mm.

| Bed | Peak error, semi-implicit | Peak error, HLL | Peak error, all three | Downstream depth error, HLL → all three |
| --- | ---: | ---: | ---: | ---: |
| Flat | 24.34 | 13.79 | 10.00 | 4.15 → 3.13 |
| 45 mm rise | 20.66 | 23.98 | 20.45 | 14.07 → 13.81 |
| 75 mm rise | 25.34 | 26.32 | 22.17 | 17.19 → 17.18 |

Every error in that table is a mean absolute difference in mm. The former semi-implicit comparison is the [prior laboratory reduction](../delta_flood_field_20261230/verified.json). Differences of hundredths of a millimetre are smaller than the reported ruler precision of ±1 mm. The average peak errors over both obstacles decreased but the large-rise downstream difference is negligible.

Including the real hump in the combined calculation reduced 17-site depth error from 17.60 to 15.91 mm for the lower obstacle and from 18.88 to 17.07 mm for the taller obstacle. At the four downstream positions, the same change **raised** errors from 11.26 to 13.81 and 10.79 to 17.18 mm. At the point 100 mm ahead of the crest the combined peak was about 58 and 56 mm too high. At the point 100 mm past it, peaks were 69 and 104 mm too low. These opposed signs are a reason to examine how the wave crosses the crest.

The 20, 10 and 5 mm meshes gave combined depth errors of 12.94, 13.34 and 13.57 mm. Halving the step gave 13.31 mm. Using integrated circular bed heights gave 13.34 mm. Both lift duration bounds raised timing error relative to the original HLL, even though both reduced depth error. None of these choices fixes the timing failure. All 54 primary and sensitivity runs closed the water budget within 3.1 × 10⁻¹⁶ m³ with nonnegative depths. The [independent audit](audit.py) recomputes aggregate errors from 24 station tables.

## Gate momentum and camera support

We kept the primary failure on record and [registered two more checks](jet-plan.md). A lifting vertical slot can concentrate velocity into a thin jet. For an unsubmerged slot, balance specific energy between the reservoir and the throat, using one discharge on both sides. The [alternative flux](jet.py) uses the open HLL flux as a ceiling and accounts for the difference in pressure and momentum across the gate. It uses a full-height or contracted jet. Neither thickness was observed. The contracted case is a sensitivity, with thickness multiplied by π/(π + 2).

| Opening treatment with wall and head | Depth error, mm | Peak error, mm | First wet error, s | Wrong wet labels |
| --- | ---: | ---: | ---: | ---: |
| Original fractional opening | 13.34 | 17.54 | 0.159 | 38 |
| Full-height jet | 14.27 | 19.50 | 0.123 | 25 |
| Contracted jet | 13.84 | 19.29 | 0.123 | 25 |

Both jets recovered the original HLL arrival accuracy, while losing some of the peak improvement. Downstream of the higher obstacle the full-height jet depth error was 17.30 mm, close to the original 17.19 mm but adverse. The central 10 mm runs and the 20 mm runs missed the specified checks. On the 5 mm grid both passed against their **same-grid** references. The fine-grid reference itself missed 27 wet labels compared with 23 on the central grid. Both jets missed 25 on each grid. The apparent change in the verdict is sensitive to the reference, so we do not select that mesh as a success. All 39 additional and repeat-control runs, with all 27 arrivals per treatment, retained nonnegative depths and closed water volume to within 3.9 × 10⁻¹⁶ m³.

Five of the 15 observed arrivals between gate and obstacle occurred before a theoretical, instantaneous Ritter dry front would have reached those stations at 2√(gH). Two in the 45 mm case still led that reference allowing one 20 ms camera frame. This does not demonstrate a bad reading. A gate jet, time origin and optical definitions can all matter. No reading was removed, relabelled or shifted.

### The upper edge of a jet may be visible above air

The apparatus report describes the advancing wave tip moving up and forward after impact. A water surface in the photographs might be the top of a jet, with air between the jet and the bed. Adding that air gap to stored water would count non-existent volume. We therefore kept this calculation **outside** the hydraulic update. For each eligible departure from the crest, project the modelled horizontal speed forward under gravity. Require speed squared greater than gravity times crest radius, a lower trajectory clear of the bed, and an already wet receiver. Add the launch thickness to the projected lower surface. At the image time compare the higher of the computed water surface and that optical envelope to the photographed height. No water is added to any cell.

In the full-height slot run, mean downstream peak error against the photographs fell from 29.55 to 18.76 mm on the smaller rise and 37.06 to 18.41 mm on the larger one. These changes come entirely from 2.57 and 2.62 m. Only 2.62 m is in the primary station set. The 2.57 m station can be obscured by the larger obstacle. The proxy changed 20 of 900 comparisons overall and improved all 20. **This is not a hydraulic accuracy gain.**

We then [registered simple height and timing controls](support.md). At the same 10 affected smaller-hump samples, depth alone missed the image by 79.04 mm, a fixed uplift equal to local crest clearance missed by 34.04 mm, and the projected surface missed by 28.90 mm. At the 10 larger-hump samples those three errors were 66.65, 19.60 and 19.42 mm. The 0.18 mm difference between the last two is below nominal ruler precision. A simple offset with the same timing explains much of the effect.

At 2.62 m, rotating the predicted additions by each possible offset among the already wet times never reduced image error on either hump. At 2.57 m, three offsets improved the smaller-rise result and two improved the larger. There are only six or seven wet times per receiver. These checks cannot identify a unique flight law. They motivate obtaining side-view frames showing both the upper and lower water boundaries and an independently timed gate before counting such measurements as water depth.

## Reproduction

Start at the repository root with Python, NumPy and SciPy. Set CACHE to a new private directory outside the repository. The prior observation reader pins the old comparison equations. Save that exact historical Git blob alongside the public documents, even if the present native solver has changed. No compiled solver or new build is required.

```bash
D=tools/validation/delta_flood_crest_20261230
F=tools/validation/delta_flood_field_20261230
export PYTHONPATH="$PWD/$F"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$CACHE"
git cat-file blob 1e370299573e0d4b6c21936772104b9acbecbff1 > "$CACHE/shallow2d.rs"
python -c 'import sys,measure,pathlib; measure.retrieve(pathlib.Path(sys.argv[1]))' "$CACHE"
```

The last command obtains the three public documents if absent. The pinned historical source has SHA-256 `56b8b13896ddc5b40bf8c04afe7a7e73bbb8ba1b2eb50340e4116275023292ae`. A shallow clone may lack that object. The same content is in `1f3d2a812:crates/fdmr-math/src/shallow2d.rs`. From a populated cache run the following offline.

```bash
python "$D/replay.py" "$CACHE"
python "$D/audit.py"
python "$D/jet_replay.py" "$CACHE"
python "$D/support.py" "$CACHE"
```

The scripts verify pinned observations, equations and previous outputs. The first step checks the unchanged HLL control against prior metrics before evaluating additional mechanisms. The audit independently checks the primary station roll-ups, budgets and files. Each replay compares the generated output to existing bytes and fails on differences, including differences from platform-specific numerical rounding.

Read the [main scores](scores.json), [stations](stations.json), [summary and controls](verified.json), [slot scores](jet-scores.json), [slot station diagnostics](jet-stations.json), [timing audit](jet-audit.json) and [optical control results](support.json). The optical checks repeat nine central runs to isolate the measurement question. Their rerun adds no independent observations.
