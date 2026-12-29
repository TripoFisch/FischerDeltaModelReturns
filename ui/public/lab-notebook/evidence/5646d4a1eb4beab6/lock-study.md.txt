# Controlled salt fronts and waves

These are single-process diagnostic tests on an isolated build of the same Sturgeon native
library as the regional trials in reproduce.md. They do not require Bay forcing, a map
projection, restricted data, a working website or any future gauge observation. Use scratch
outside the repository. Read each plan for the primary window and detector. Save unrounded
errors. Differences from a field forecast include scale, wall drag, missing lateral circulation,
and unknown gate motion. Do not interpret the laboratory errors as forecast error bars.

## Straight locks

1. Nogueira et al., [Rome density currents, tables 1 and 2](https://repositorio.lnec.pt/bitstream/123456789/1002786/1/C12_2011_Nogueira_et_al.pdf#page=2). Re-entered the
four reported physical settings and measurements in roma.py. Coordinates start at the
left wall. Use the gate at 0.15 m, front at 1% density excess, a 25 Hz reporting clock
and the reported end of the early phase for each run. That last quantity is a scoring
window, so the experiment does not predict the time of transition. Test the first point
past the cut, not a line through the origin. Equivalent salinity inverts Sturgeon's density
at 10 degrees C. High values outside the seawater range are only numerical labels for buoyancy.
2. Wu and Dai, [JHR 2020, tables 1 and 2](https://homepage.ntu.edu.tw/~hdai/papers.files/JHR2020.pdf#page=5).
Save the article privately as $SCR/jhr2020.pdf. The hash is in taiwan.py. Extract 50
unique releases, including one homogeneous control. Use measured thickness-weighted density.
Keep tabulated central values and asymmetric ranges. Those are experimental spread, with
no assigned confidence level. Observe a speed by fitting a line to the detected front in
metres over 2.5–6 s, then repeat over 3–5 s. The native free surface approximates the
experimental lid. The analytical estimates use no discharge from the measurements.
3. O'Mahoney et al., [Dutch lock control, figures 15 and 16](https://pure.tudelft.nl/ws/portalfiles/portal/178011707/o-mahoney-et-al-2024-the-effect-of-bubble-size-on-lock-exchange-density-currents-through-bubble-screens.pdf#page=11).
Save as $SCR/delft.pdf. Use the single run without a bubble curtain. Check the file hash
and visually check axes, dashed and solid curves, especially where they overlap. GUIDE
identifies the line. Sampling both plots checks extraction of the same curve. The 0.02
fraction sensitivity is a reading assumption. The source prescribes about 20 kg/m³
contrast. Do not turn a second drawing or a 5-second time shift into a repeated trial.

## Reproduction

Use the shared Python path in reproduce.md with NumPy, pandas, SciPy, Pillow and pypdf.
Run in this directory or an identical writable study copy. Scratch is private. Use a
single BLAS thread. Check resulting measurement counts, budgets and extrema before scores.

```sh
python -B roma.py control
python -B roma.py suite
python -B similarity.py scales
python -B similarity.py film
python -B taiwan.py audit
for triple in '1 .0125 native' '100 .0125 prototype' '10 .0125 middle' '1 .00625 fine' '100 .00625 large' '100 .025 quart' '1 .025 coarse'
do
    set -- $triple
    python -B taiwan.py "$1" "$2" material,integrated,horizontal "$3"
done
python -B delft.py build
```

In the scale tests the plan keeps the same gravitational acceleration and scales Manning
roughness as the sixth root of length. This is a sensitivity test of dimensional parameters.
It does not preserve the fluid Reynolds number. A negative buffer label denotes pure
liquids in layers with zero counterpart thickness. Only one of the identical analytical
Taiwan tables is needed. Calculate errors with front_stats.py, first checking that the
native tables exist. Its second pass adds whatever independently named plane trials were run.

## Waves in a full-size marsh

Möller et al., [manuscript and physical inputs](https://api.repository.cam.ac.uk/server/api/core/bitstreams/cf1cf1a3-204e-49e3-a67d-a3fa45847b82/content#page=4),
lines 74–85, methods, figure 2 and stem table. SHA-256
cd2b998094891c93e20f69007be24ffe0eecdbb421e30380094a17034bbf0cdd.
See also [PANGAEA collection](https://doi.org/10.1594/PANGAEA.836217).
The seven percentages are observations read from the paper. The archive links for
the underlying records did not resolve during this test. No synthetic time record,
uncertainty distribution or repeated wave counts are inferred.

Run `python -B canopy.py`. Use reported heights for regular waves and root mean square
height for irregular waves. The shoaling check converts the latter to significant height
only to check that no breaking occurs. Integrate plant energy loss over 40 m at 2 m depth.
Use one incident drag coefficient throughout. Each extreme of stem density, width and
height is a sensitivity calculation. The half-height comparison represents deflection
imperfectly. The empirical seagrass alternative uses other vegetation. The source-specific
drag fit reuses the outcomes and is only a diagnostic. Water-level change, spectral
evolution and loss at the bare bed remain unresolved.

