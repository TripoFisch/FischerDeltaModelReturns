# Historical Gate current comparison: 32 transects

The broader comparison improves on the earlier one-snapshot assessment:
native SFBOFS beats zero overall **and in the aggregate 30–60 m panel**. The
earlier ten-minute deep harm remains a valid local result, but does not represent
the whole campaign. A fixed model-only depth-uniform control improves aggregate
error further, with local harms of its own. No uniform override is proposed or
deployed.

The campaign spans **2017-02-27 17:53:12.53 to 2017-02-28 10:30:28.52 UTC**,
about 16.62 hours. All 20 frozen hourly source fields were available. All 32
transects contribute 670,138 supported measured cells from 9,826 profiles.
The input retains 9,843 ensembles and 1,653,624 exported bins: 970,416 bins lack
finite observed east/north components, and 13,070 of 683,208 finite measured
cells lack complete native depth support at the actual brackets. There are no
missing source hours, nonincreasing February clocks, outside-mesh or dry-cell
exclusions in this run.

| Comparison on identical support | Native 3D | Depth-uniform source | Zero |
|---|---:|---:|---:|
| All cells, vector RMSE (m/s) | 0.573130 | **0.530664** | 0.920039 |
| Equal-profile RMSE (m/s) | 0.600580 | **0.561765** | 0.807319 |
| Equal-transect RMSE (m/s) | 0.575133 | **0.533809** | 0.915176 |
| Percent-good 100, 627,222 cells, RMSE (m/s) | 0.568086 | **0.525223** | 0.906192 |
| 30–60 m, 232,263 cells, RMSE (m/s) | 0.560505 | **0.499591** | 0.832721 |
| 30–60 m, equal-profile RMSE (m/s) | 0.560890 | **0.523672** | 0.797420 |

Native versus uniform vector RMSE is 0.541260 versus 0.495748 m/s in the first
11 transects, 0.624778 versus 0.591508 in the next 11, and 0.554712 versus
0.505013 in the last 10. These chronological thirds were fixed before outcomes.
Native improves versus zero in all three thirds; the uniform control improves
versus native in all three. Correlated bins/profiles are not independent samples,
and no significance claim is made.

![All-transect equal-profile errors](evidence/transect-errors.png)

## What the controls distinguish

Both fixed phase probes worsen campaign error. On 669,793 common cells, nominal
native RMSE is **0.573226 m/s**, versus **0.620019** at −30 minutes and
**0.597637** at +30 minutes. This rejects neither smaller offsets nor other
timing defects; it supplies no basis for adopting either tested shift.

On 663,106 cells common to all position probes, nominal RMSE is **0.574998 m/s**.
East, west, north and south 25 m probes give **0.575598, 0.575639, 0.574502 and
0.576385 m/s**. Small aggregate changes under these particular probes do not
resolve geographic realization or represent an uncertainty bound. Perturbations
change bed support, so every branch's exclusions and common mask are retained.

There is direct evidence of a vertical-profile mismatch. Equal-profile native
MSE decomposes into **0.197241 m²/s² bulk plus 0.163455 m²/s² residual shape**.
The uniform control gives **0.188903 bulk plus 0.126677 shape**. Its total gain
thus includes a bulk change: preserving the full modeled-column mean does not
preserve the mean of the partly observed column. The separate residual-shape
decrease is the relevant evidence for vertical structure.

Among 5,283 profiles with both 2–10 m and 30–60 m cells, native deep-minus-shallow
vector-contrast RMSE is **0.904292 m/s**, versus **0.801421 m/s** for zero vertical
contrast. Observed mean deep-minus-shallow east/north contrast is
**(−0.191510, −0.060858) m/s**; native is **(+0.330213, +0.034465) m/s**.
The mismatch is not simply excessive shear amplitude: mean within-profile
depth SD is smaller in native currents (**0.197950 m/s**) than observations
(**0.310080 m/s**). Direction and shape matter. Geographic, averaging, source
physics and measurement limitations remain possible contributors.

The magnitude of the modeled hourly derivative times five seconds has median
**0.000467 m/s**, 99th percentile **0.001438 m/s**, maximum **0.002188 m/s**.
This is only a coarse model sensitivity scale. It is neither a recovered
five-acquisition duration nor a bound on unresolved observation/model variation.

## All harms remain visible

Transect indices below are zero-based chronological indices, with original
member names in `inventory.json`. `all-panel-metrics.csv` contains every panel
and all positive/negative differences; `results.json` retains full precision.

- Native exceeds zero in all-depth cell-weighted RMSE at transect **15**.
  Equal-profile native harms occur at **12, 14, 15, 16 and 17**.
- At 30–60 m, native harms versus zero occur at **4, 14, 29 and 30** in both
  cell-weighted and equal-profile RMSE.
- The uniform control is worse than native in all-depth cell-weighted RMSE at
  **6, 7, 13, 14, 15, 16 and 17**. Equal-profile harms occur at **6, 7 and 14**.
- At 30–60 m, uniform harms versus native occur at **15 and 16** in cell-weighted
  RMSE, and **10, 13, 15 and 16** in equal-profile RMSE.

Every old snapshot pair is reproduced: **9,858 pairs**, native RMSE
**0.684223864 m/s**, with the previous deep equal-profile harm preserved in the
preceding report. Five of those cells fail full depth support at a new adjacent
hour. On the exact 9,853-cell common support, old snapshot / actual-bracket /
uniform RMSE is **0.684360 / 0.684879 / 0.674979 m/s**. Actual temporal brackets
alone do not repair that previously observed error.

## Verification and next decision

Fifteen manufactured/regression tests pass, including physical cell integration
before time interpolation, full support at both brackets, dry/missing/nonfinite
refusal and old-cohort null retention. The independent scalar checker performs
**157,634 checks**, including 94,614 witness component checks, 656 metric groups
and exact old-snapshot overlap, with maximum absolute difference **3.70e−14**.
Independent original-token/native extraction performs **3,651,649 checks**,
covering every original February ensemble/bin/finite observation and all source
hashes. A separate reviewer reconstructs all profile MSE terms, depth spreads,
5,283 contrasts and native full-column uniform predictions: **113,276 checks**,
including **13,520 uniform components**, maximum difference **4.44e−15**.

The numerical operator checks reveal no demonstrated production implementation
defect, so no solver repair is made. A concrete next mechanistic test is a frozen
operator ladder on these retained historical fields: native physical depth-cell
support; current production coarsening and its declared surface/bed/depth-mean
view support; then the published barotropic current increment on the identical
eligible observations. Check the invariant that a common barotropic increment
changes bulk but not within-profile vertical contrasts, and separate spatial
remapping losses from vertical-view support. Unsupported view-to-cell mappings
must remain excluded rather than pretending a depth mean is a measured 0.5 m
cell. That would test whether production processing adds error beyond the native
profile mismatch. It has not been run here.

The current result remains conditional on nominal ensemble starts and compatible
geographic coordinates. It spans one survey campaign, includes exposed earlier
snapshot data, and is a retrospective nowcast comparison. It establishes neither
forecast gain, a transferable correction, resolved averaging/geography nor
validation of the published corrected-layer product.
