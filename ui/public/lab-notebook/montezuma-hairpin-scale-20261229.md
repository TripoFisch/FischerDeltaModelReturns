# Should the surveyed Sunrise turns change the water resistance or salt mixing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-hairpin-scale-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The two Sunrise turns support small hydraulic changes. A much larger relative change is plausible in the distance over which salt spreads. Both can be represented without changing the network.

## Question

Do the recovered bends in channel 479 imply a physically resolvable change in either resistance or lateral mixing?

## Method

Compare the two frozen input geometries, reconstructed water corridors and bend angles. Calculate two bounds for energy loss and estimate longitudinal dispersion from the available transverse mixing distance.

## Measured

Reference Manning coefficient and dispersion length, section depth and radius at three levels, internal transport faces, excess velocity head, distance to the well-mixed limit and two dispersion length estimates.

## Results

The two hydraulic packages agree on 3,228 m of channel, 16 salt cells and the original 32.61 m dispersion length. The five section widths match the first survey reconstruction at all three levels.

At +1 m, width averages 23.0 m, depth 1.32 m and hydraulic radius 1.28 m. The recovered route adds 2.21 velocity heads in the geometric proxy, or 1.84 on the least curved alternative. Including all tight turns without credit for older roughness gives 2.74 heads. Manning resistance would change from 0.03450 to 0.03520 or 0.03536.

Fischer’s long-time estimate gives 41.92 m compared with 38.09 m allowing incomplete mixing during transit. The two other levels give 44.04 and 44.09 m for long-time spreading. The +1 m development distance averages 1,768 m, ranging from 568 to 2,831 m at individual sections.

## Physics

Both stronger resistance and wider spreading are testable on the original grid. The channel exceeds the steady-flow development distance at the reference level, but a tide can reverse before water traverses it.

## Prediction

No concentration, water-level or discharge observations entered this calculation. It establishes no gain in accuracy.

## Decision

Test the two resistance and two dispersion estimates separately at the registered central level. Leave the other reaches, starting conditions and public settings intact.

## Limitations

These are sensitivity bounds based on the existing model cross sections and an aerial bank trace. Neither actual bend losses nor the effective salt mixing length has been surveyed.

## Reproduction

In the same protected-data-free development setup, run `python -Bu hairpin_scale.py` in this study after reproducing the western route and transect checks.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · The repeated section checks passed. Registered two test ranges for the next study.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-hairpin-scale-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-hairpin-scale-20261229.json)
