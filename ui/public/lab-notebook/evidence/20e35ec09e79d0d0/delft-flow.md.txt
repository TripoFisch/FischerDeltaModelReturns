# Tides, shear and independent estuaries

Use the paper, digest, scales and boundary cautions in [the Delft study](delft-study.md). In all cases start the water calculation without reading salt observations. Unknown forcing details, including the actual upstream modulation and mouth salt, limit the interpretation. This is an idealization of the experiments.

```sh
for f in rigter prismatic momentum field; do
  g++ -O3 -std=c++17 -Wall -Wextra -pedantic -shared -fPIC "$f.cpp" -o "$SCR/$f.so"
done
python -B rigter.py
for dx in 500 250 125; do
  python -B rigter_depth.py $dx
  python -B prismatic.py $dx 01234567 1 .0003 salt
done
python -B prismatic.py 250 01234567 .7 .0003 brackish
python -B prismatic.py 250 01234567 1 .00015 lower
python -B prismatic.py 250 01234567 1 .0006 upper
```

Use the [cross-study commands](cross-study.md) before `python -B flat_report.py`. Each row in flat-comparisons.csv is a method, spatial resolution, weighting and inclusion rule. Count each distinct forcing once. For a sensitivity, keep the repeated reference included in each of the six series. Use relative differences divided by the observed reach at each end, pooling all available observations separately. The reduced comparison removes the two highest discharges. The thesis reports rounded scores in Tables 7.1 and 7.2. Its relative-error convention is described in words while its printed equation omits the denominator. Its exact observation weights and unreduced prediction arrays were unavailable. Keep each published result distinct from a paired comparison.

## Implementation

The nonlinear hydraulic control uses a conservative two-stage update, a characteristic at each end and a signed quadratic drag. Save the exact integrated intercell volume flux. Compare its fundamental with the original harmonic solution. No experimental velocity series is used to fit its friction.

The salinity experiments use the same recurring hydraulic cycle and bed geometry. The cell equation advects the mass, updates water and exchanges mass with neighbouring cells implicitly under zero-gradient end conditions for the diffusive component. Inflow carries prescribed salinity. Positive flow goes inland. Variant 0 advects alone. Variant 1 applies the model's steady channel formula for Fischer dispersion on prototype dimensions. This reproduces the law, not an entire production run. Variant 2 corrects its distortion under the experimental length scales. Variant 3 evolves a lateral shear memory. Variant 4 integrates a vertical stress and density shear profile with a bound on counterflow. Variant 5 combines the two. Variants 6 and 7 use the oscillatory response, with and without the vertical approximation. All pressure terms require the sign of the physical concentration difference.

## Transfer to real surveys

Read [the frozen settings](field-freeze.md) and the published field tables in Appendix B. The geometry data describe areas and widths with one or two exponential rates. In each segment solve the linearized periodic momentum and storage equations together, iterating on local friction with mean river discharge. Prescribe the reported tidal range at the ocean and zero oscillating discharge at the head. Terminate the converging part at the reported river width. Since upstream reflection is uncertain, the second domain adds one quarter of a shallow-water wavelength of uniform river. Use a uniform salt boundary on the seaward inflow. Transport uses the evolving cross-sectional area and the same eight-layer pressure calculation with the flume distortion removed.

```sh
python -B world.py water
for arm in 6 4 0; do
  for ext in 0 .5; do
    python -B world.py 500 "$ext" "$arm" 1 32
    python -B world.py 250 "$ext" "$arm" 1 12
    python -B world.py 250 "$ext" "$arm" 13 19
    python -B world.py 250 "$ext" "$arm" 20 32
  done
done
python -B world_summary.py
```

The criterion in section 4.2.2 changes from about 0.38 ppt in the flume to 0.01 ppt in the field. Interpolate the first downward crossing of the mean salinity during each time step and compare the largest penetration with the reported survey limit. Column 0 is the vertically uniform transport reference. Column 4 includes pressure and shear. Column 6 allows stable stratification to inhibit mixing. All three use the same bulk water.

Exclude an inconsistency of over 10% at a geometric join or terminal depth, an exposed bed, or a failed physical or numerical check. The speed guard returns −7. The primary screening rule additionally requires every method to settle within 160 cycles, no bottom intrusion at the inland edge, and the field observation inside the domain. The broader provisional result includes the latest finite step before that test. Differences in coverage preclude ranking two resolutions by their own means. An equal-estuary estimate weights the mean at each river equally. These are dated physical reconstructions with unknown local branches and no measured harmonic velocities. The directly checkable variable is maximum reach. No residence or concentration-profile score is inferred from it.
