# Where do two rivers become one?

These studies move from a measured flume to full-scale field observations. The test at the fork is which current a sample belongs to. The section-average import must be correct before choosing a representation for the point.

## Inputs and support

Run in a disposable copy of this directory using the study environment in [reproduce](reproduce.md). Leave the checked-in tables intact. The confluence download is independent of the private Bay data. Use `junction_archive.py` on a network-enabled staging copy and verify the two exact publisher versions and hashes against `junction-source.json`. Use read-only source archives. The source ZIPs, per-reading intermediates, object code and dense field arrays stay outside Git. Calculations use Python, pandas, NumPy, SciPy and openpyxl. Run the numerical steps offline.

* [Pouchoulin and colleagues, methods and Table 1](https://doi.org/10.1029/2019WR026367) and [Lyon surveys](https://doi.org/10.5281/zenodo.3877520). Three visits in 2018. Conductivity standardized to 25 °C, reported here in µS/cm. Treat this quantity as a mixing proxy. Temperature can reverse the density ordering. Use the published relative density separately. The `paper` source values for Rhône and Saône are 560 and 680 in March, 475 and 740 in May, 480 and 980 in October. The alternate `scripts` values are 580 and 680, 480 and 740, 487 and 1044.
* [Li and colleagues](https://doi.org/10.1029/2025WR040229) and [rounded junction survey, version 2](https://doi.org/10.6084/m9.figshare.29632964.v2). Incoming 40 and 20 L/s, downstream free surface 0.13 m. Point samples across partial profiles do not give a direct depth mean. The main comparison uses a narrow band 35–47% of the depth above bed. Preserve the full profile and power-law sensitivity.
* [Duguay and colleagues](https://doi.org/10.1017/jfm.2023.656), Sherbrooke physical junction. Table 1 and circulation evidence at four depths downstream. Source PDF SHA256 f3f5b8273181fd9cc14fff6d1aefe037c4e258d9203cd99be5551ab010a964c4. Test only the observed pattern where numerical station series are unavailable. Zero simulated circulation in equal-density runs is a real shortcoming.

## Lyon and Sherbrooke

Use the [vertical plane build](plane-replay.md), copying the archived text of the C++ input to its compile name. In Lyon, match discharge coordinates to position and depth. Use logger shifts in seconds of +15, −120 and −170 by month. Exclude probe 91 in May. Check the March position mismatch with both end assignments. Use 20 equal-discharge bins, equal votes across passages, three relative depths and a separate all-tiers check. A transverse contrast is west minus east across outer quarters. A vertical contrast is bottom minus top wherever both were sampled. Survey results average section RMS equally, including partially sampled sections in the nominal variant. Missing bins stay missing. The rectangular-plane calculation maps equal areas onto discharge bins, an assumption rather than a measured velocity map. The 5% stress is a sensitivity check, not a statistical confidence interval.

```sh
python -B lyon.py
python -B lyon_bands.py
python -B lyon_audit.py
for n in 12 24
do
    python -B lyon_plane.py "$n" all allfine blank clear less more primary square tracer tracerfine wall
    for k in 0.25 1.0
    do
        python -B transit.py "$n" "$k"
    done
done
python -B lyon_plane.py 48 all primary square
python -B lyon_score.py
python -B sorting.py
for n in 12 24
do
    for mode in bulk local half jump combined flipped
    do
        python -B feedback.py "$n" "$mode"
    done
done
for mode in primary zero bulkfine localfine
do
    python -B feedback.py 24 "$mode"
done
python -B feedback.py 48 bulk
python -B feedback.py 48 local
python -B feedback.py quebec
python -B feedback.py review
```

Use the comparison files for each section and performance files for equal-section means. Read successive variants for the same source and observation convention. The physical tank provides a test of a mechanism, never a fitted Delta time constant.

## Rounded flume

Read the source selector in `flume_support.py`. Do not promote measured velocities into input conditions. Keep the test driver text as source, separate from the unchanged Sturgeon module. Module SHA256 56b8b13896ddc5b40bf8c04afe7a7e73bbb8ba1b2eb50340e4116275023292ae.

```sh
sha256sum -c rounded-locked.sha256
python -B flume_support.py
(
target="$SCR/confluence"
cp "$ROOT/crates/fdmr-math/src/shallow2d.rs" "$target/shallow2d.rs"
cp rounded.rs.txt "$target/rounded.rs"
cd "$target"; rustc --edition 2021 -O rounded.rs -o rounded
sha256sum shallow2d.rs;rustc --version
)
for s in 1 2 4
do
    for group in control shape rough
    do
        python -B rounded.py "$group" "$s"
    done
done
python -B flume_score.py
```

The numerical receipt for each bed, approach and grid is named lig-scale-arm.json. Check balance, late trends, motionless start and actual outflow before comparing velocities. The post band score is the square root of the mean squared horizontal vector discrepancy in m/s over fixed support, independent of the point count elsewhere. Uniform, two parallel streams and the frictional variant give distinct controls. Roughness and approach comparisons are sensitivity checks.

