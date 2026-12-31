# Did the Delta replay and its DSM2 comparison start from the same water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-reference-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

Two hydraulic archives covered the same dates but started from different water. With matched inputs, the original Sutter deficit shrank from 3.80 to 0.05 m³/s. The wetland hypothesis still improved Sutter and Miner substantially, but lost at neighboring branches.

## Question

Do earlier apparent wins at Miner and Sutter persist when the exact same historical tide file drives both models?

## Method

Verify six warmed Sturgeon histories by rerunning the operated, nonlinear 553-channel network. Use each exact issue and end time. Compare the hydraulic levels, signed flows, channel and pool volumes, pool opening rates and historical external transfers at the recorded precision. Screen five earlier comparisons for a change in hydraulic archive.

Rebuild DSM2 station rows from the very same file that generated the Sturgeon initial water and supplied its forcing. Use the original seven-site gauge screen and separately the later ten-site comparisons. Verify the old published errors before interpreting any change. Check raw DSM2 rows and a time-weighted sensitivity. Reuse the original criteria for two connected wetland trials.

## Measured

For each matching station, root mean squared error of discharge in m³/s and level in metres with the mean removed once per start. Read level values as centimetres after multiplying by 100. Count strong flow direction misses when sign is confirmed by index current. For each comparison, negative error differences favor Sturgeon.

## Results

The November 19 archive reproduced all 6,049 five-minute states for each of six launches, including their warmup. The older reference had nine pools, the matching one ten including McCormack-Williamson. Initial river levels differed by up to 19 cm for the five affected starts. The November 19 comparison itself was unchanged.

Under the original 3,942-pair Sutter screen, Sturgeon scored 37.029 m³/s against 36.980 for matching DSM2, compared with 33.223 in the older archive. The shear trial scored 37.088. On the stricter current screen Sturgeon scored 37.052 against 37.003, compared with 33.249 before. The 3,934-row baseline is nearly tied. Strong sign misses were 545 against 546.

Over four later starts the untreated Sutter and Miner scores were 48.024 and 98.730 m³/s. Matching DSM2 scored 47.981 and 98.721. The pressure calculation with a center taper scored 35.390 and 35.767. Sutter’s 5,178 strong readings included 674 sign disagreements against 955 for untreated Sturgeon and 956 for DSM2.

Ryer improved from 567.51 to 490.83 m³/s, against 567.81 for DSM2. The wetland test beat DSM2 in six of ten supported discharge pools and all ten centered levels. At Steamboat, Sacramento above the Cross Channel and the Cross Channel itself, apparent flow wins became losses. The errors were 42.70 against 41.60, 76.44 against 73.15 and 53.26 against 50.80 respectively. Shag remained worse at 95.12 against 94.95.

The alternative DSM2 time weighting put Sutter at 47.85 and Miner at 98.63 m³/s. This does not remove the later wetland advantage at those two stations. Differences of a few hundredths between the untreated models are too fragile to describe as convincing wins.

## Physics

Hydraulic history, operating rules and storage topology matter even for two streams on identical station clocks. Verifying dates alone is insufficient. The updated direct pump export changes four Clifton Court columns and one inferred starting volume. Reconstructing the original export after solving recovered the archived values exactly without changing the hydraulic solutions.

## Prediction

Most of the earlier apparent Sutter disadvantage was the difference between the historical files. The pressure response to restored storage remains large on the same-file comparison. The near tie on the original river makes small advantages elsewhere particularly vulnerable to forcing differences.

## Decision

Use the matched historical reference for this fork comparison. Annotate the affected earlier studies and preserve their original calculations. Reject live deployment of either restoration treatment. Continue to a fully nonlinear comparison.

## Limitations

These are previous historical development runs with realized boundary conditions. They are not forecasts made before reality was known. The same file aligns initial and external data, but internal gate response, channel expansion and solver dynamics can still differ. The clock weighting sensitivity cannot reconstruct every DSM2 substep.

Support varies across sites. Two later Steamboat starts and one Cross Channel start meet the discharge rule. The comparison changes no observations and covers neither independent start dates nor the separate public salt leaderboard. The September 18 case and protected archives were not opened.

## Reproduction

See affected.md, appendix.md and clifton.md for the scope and export checks. Use the same analysis environment and verified historical folders as prospect_transfer_20261231, plus this folder in PYTHONPATH. The compiled Sturgeon hydraulic binding is required. Set W to the trusted water collection and X to the corresponding field projection archive.

Use the archived November 19 materialization as BASE and the December 4 hist_fc_mss.h5 as PRIOR. PRIVATE holds the previous transfer, passage, taper, down-src, inflow-src and transfer-src folders. LAB holds the original forks and meter sources. Create an empty secure OUT.

Run control.py BASE PRIOR OUT 08-19 09-03 10-03 10-18 11-02 11-19, then common_water.py BASE PRIVATE OUT, common_grade.py PRIVATE LAB OUT and original_mask.py LAB OUT. Use verify.py on the published summaries without raw station data.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Use the matched historical reference for this fork comparison. Annotate the affected earlier studies and preserve their original calculations. Reject live deployment of either restoration treatment. Continue to a fully nonlinear comparison.
- 2026-12-31 · The endpoint-clock-20261231 check corrected the description of the November 19 archive. The primary DSM2 channel flow already uses 60% of the current flow and 40% of the previous flow, matching Sturgeon’s five-minute convention. The additional weighted series averages it a second time. It tests extra smoothing. The primary results and decision stand.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-reference-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-reference-20261231.json)
