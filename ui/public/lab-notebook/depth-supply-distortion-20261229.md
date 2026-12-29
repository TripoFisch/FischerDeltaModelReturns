# How reliable is the extra tidal response when the river or gauge changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-distortion-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Adding two tidal interactions improved the average at Port Chicago on every start. Combining them with a midpoint estimate helped more there but caused new large errors elsewhere.

## Question

The earlier tide products reduced average error on six opened dates. Do they still help under long reporting delays, altered gauge scale and changes in the underlying salt level?

## Method

Keep the earlier compound tide adjustment independent of the closing-level rule. Compare frozen travel, fading with products, products over the full graph, a less complex twice-daily square alone and the cross-product alone. Use the earlier astronomical coefficients, rank checks, offsets and matched time support. Reproduce the preceding product estimates. For each split of the extra nonlinear terms use a simultaneous fit with the base tide and linear drift.

Consider two explanations for the large November salt correction. A short-lived high reading can shift the whole estimate, or the actual seasonal salt source may be changing. Compare the midpoint of prior high/low levels against an end-window robust estimate. At a saline end only, require that the initial correction persist in each of three daily windows and keep only its supported part after the five-day offset decays. Test the opposite rule of placing equal weight on every level regardless of strength. Keep the pure products and earlier controls visible.

Check the six starts, Port Chicago, seven and five QUAL geography groups, the 35 other gauges, all delays and ±3% scale, late leads, all adverse changes and counts over five percent. A small improvement over the earlier product is insufficient if created by one date.

## Measured

Require both credible physical support and no hidden regional harm before an independent trial. Do not declare skill on earlier development targets. Separately display the controls, including the original fade and held reading.

Reject a clock overlap or unknown digest. Preserve adverse and missing results. No promotion or post hoc choice of a model from these dates. Any promising candidate needs independent dates and archived issue-time inputs. Document the six starts, the three dates with concurrent QUAL scores and the other three dates separately. Use the prior 24-reading minimum and original coverage rules for each scoring band.

## Results

The extra tide terms reduced 14-day or available-window error from 374.49 to 369.16 µS/cm. Of 231 station periods, 179 improved and three worsened by more than 5%, all on November 19. The cross term alone scored 371.25 and the twice-daily square 372.48. The product estimate stayed below its baseline under each earlier cutoff and both 3% scale changes.

Adding the midpoint correction reduced the regional mean to 366.57 and Port Chicago from 1,854 to 1,661 over six starts. It improved every start there. However, 10 cases in the region deteriorated by more than 5% over the whole window and 36 over five days. The 35 other locations rose from 225.60 to 227.75 over five days. The midpoint lost to products alone with records cut off six or 24 hours early.

For the 21 historical QUAL comparisons the midpoint averaged 558 against 859 and won all 21. Over five days it won 20 of 21. On the full regional set it beat a last reading 122 of 231 times. Retaining only salt offsets supported by three cycles yielded 371.18, median correction 370.31 and full retention 370.06.

## Physics

The two astronomical products allow asymmetric tidal mixing. A robust central level helps separate this response from the current salt supply. Neither fit measures incoming salt flux.

## Prediction

These are station reconstructions on already opened dates. The compound response was carried over from earlier work. Its combination with the robust midpoint is exploratory. None is an archived issued forecast.

## Decision

Retain the component trials for independent evaluation. The regional short-lead regressions and lack of untouched cases rule out a recommendation to change the model.

## Limitations

The six starts were already studied by multiple prior methods. The extra products were a frozen diagnostic this round, while combining them with new salt controls is exploratory.

The study base is 7d2ad8bfe660f3e9c5b095b9cf7d23e50b2e7735. The six open, previously examined historical starts span August 19, September 3, October 3, October 18, November 2 and November 19, 2026. Retain the prior seven-day observation histories through the issue and the exact 336-hour targets, with November 19 limited to 332 hours. The first scored quarter hour follows launch. September 2026 and November have different data availability. Use only the earlier local historical snapshots. No reserved periods, 2022 profile data, competitor runs, network retrieval or solver changes.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the component trials for independent evaluation. The regional short-lead regressions and lack of untouched cases rule out a recommendation to change the model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-distortion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-supply-distortion-20261229.json)
