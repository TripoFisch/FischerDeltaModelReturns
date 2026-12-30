# The 1986 New Hope shoreline from earlier pictures

**One partially cloudy image looked like a temporary loss of floodwater.** At 260 of 1,017 cells, the standard water flag showed wet on 21 March, dry on 30 March, then wet again on 6 April. A second water flag on the same clear pixels showed only two of these temporary dry sequences, and a green versus infrared comparison showed one. This is poor evidence for a sudden drainage and refill. Keep the discrepancy visible.

The hydraulic result also depends on when the estimate started. From 6 April, carrying forward the preceding loss of water volume missed 172 of 3,024 cells on 22 April. Holding the 6 April picture missed 1,261. Starting on 21 March, the same calculation extrapolated too little loss to explain 6 April. No alternative passed every prospective check.

## What changed in the test

The [earlier outlet comparison](../new_hope_outlet_20261230/README.md) used two bounding images to interpolate a third. Here each calculation uses only **earlier** images for its starting elevation and rate. This is a retrospective test of a previously studied event. It cannot establish what data were available in 1986. We use modern terrain, a current permanent water mask, dates already seen in other work and a pumping comparison from a later event. We make no change to a model, outlet, forecast or map.

The [protocol](plan.md) fixes the comparison before scoring. [USGS Landsat 5 Collection 2](https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands) image windows and [USGS 3DEP](https://www.usgs.gov/3d-elevation-program) terrain come from the [historical event cache](../new_hope_events_20261230/README.md). We rebuilt the masks in the [corrected ground coordinates](../ground_projection_20261230/recheck.json), checking the source and calibration hashes. The [field record](fields.json) gives the actual acquisitions and coverage. No missing date is treated as dry.

- Fit the equivalent water level at each of the last two dates from the number of cells marked wet, using the same observable training cells on both dates. A higher fraction of wet ground means a higher common water surface. The terrain supplies a full storage curve in cubic metres. It covers 311,026 active survey samples, equivalent to 30.10 km².
- Train on alternate roughly kilometre-square tiles, test on the others, then swap. Add cell counts across the two disjoint evaluations. Do not add the two volume estimates, because they describe the same ground. Repeat for the ordinary majority and the stricter 90% definition on both images and terrain. There are 36 cells where less than 90% of the surveyed footprint is active land. Those cells remain scored and cannot be 90% wet under the land-only representation.
- Use actual elapsed seconds. Each loss rule operates alone. Clip at empty storage and never assume a second removal. Holding an observed image uses the old mark when available. The equivalent model level supplies an explicit fallback for missing marks. Keep the partially visible 30 March and 17 May acquisitions out of every estimated rate. Neither 15 April nor 1 May had eligible cells.
- Keep the same latest forecast for all future leads within each issue. Refit only when starting a new issue. For timing, use the first later broad-coverage image showing a dry cell. Exclude initially dry or unknown cells and incomplete comparison sequences. Record later rewetting and cases where both sequences remained wet. There is no claim of an exact drying hour.

## The front over changing terrain

The [recession calculation](edge.py) uses the height at which each fine sample floods. It adds the length of an exposed edge when the lower side floods and removes it when the other side fills. The rectangular edge lengths are approximately 8.72 and 11.1 m. Dry or inactive neighbours count as an edge. Perimeter includes holes and small ponds.

For a common water level h, write V for volume, A for wet area and L for shoreline length. Since dV/dh = A, constant net outflow means advancing V at a fixed rate. A loss proportional to area means advancing h itself. Our alternative estimates a fixed loss per metre of shoreline. Its coordinate is the integral of A/L over elevation. Use the observed change in that coordinate over the earlier interval and invert it after each elapsed time. Areas and lengths change only at the surveyed elevation breakpoints. We also test the perimeter on coarse 99.9 m cells using first wet contact and a compact circular perimeter of the same area. All branches use fine water storage.

This is an equilibrium limit. It has no travel-time delay, discrete gates, slope-driven momentum or resolved pump intake. A perimeter-dependent loss is a hypothesis about margin exchange. Counting a cell edge does not make it an outlet.

### Errors against the next broad view

Counts below are incorrect majority wet or dry labels. A smaller number is better. Both principal estimates look about 16 days ahead. The last column shows the nearly dry tail.

| Loss or comparison | 21 March → 6 April, 2,755 cells | 6 April → 22 April, 3,024 cells | 22 April → 8 May, 3,024 cells |
| --- | ---: | ---: | ---: |
| Hold observed picture | 525 | 1,261 | 589 |
| Hold estimated level | 535 | 1,264 | 576 |
| Constant volume loss | 459 | 172 | 10 |
| Constant vertical decline | 463 | 546 | 63 |
| Loss per metre of shoreline | 451 | 204 | 10 |
| Coarser perimeter | 459 | 437 | 10 |
| Compact perimeter | 460 | 377 | 10 |
| Jones Tract 300 ft³/s scale | 98 | 153 | 10 |
| East Pond seepage scale | 159 | 770 | 253 |

The 14–21 March images imply only 0.13 and 2.41 m³/s net loss on the two training halves. Extrapolating this rate left 457 cells incorrectly wet and two incorrectly dry on 6 April. By the 21 March–6 April interval the two estimates were 8.80 and 8.46 m³/s. The 6–22 April estimates were 8.60 and 8.68 m³/s. These are inferred from images and terrain. They cannot independently identify a pump schedule.

The [Jones Tract review](https://www.usbr.gov/mp/nepa/includes/documentShow.php?Doc_ID=2435#page=46) supplied the later sustained rate of about 300 ft³/s, or 8.50 m³/s. Its similarity to this event was already known. In the second principal test it cut errors from 81 to 61 on one spatial side but raised them from 91 to 92 on the other. Thus it missed the registered requirement for both sides. The [USGS East Pond residual](../delta_flood_field_20261230/east.json) supplied 26.3 mm/day for a different sensitivity. Neither is a measured New Hope release.

With the strict 90% definition, the fine shoreline method gave 415 versus 421 mistakes on 6 April and 144 versus 172 on 22 April, compared with volume alone. The later result changes direction under the ordinary majority rule. On 8 May the constant-volume branch said every cell was dry, missing all ten remaining majority-water labels. In the 6 April issue, the volume law got the drying interval right for 1,601 of 1,763 initially wet cells, against 1,577 for shoreline length. [Complete outputs](scores.json) include false wet, false dry, wet overlap, longer leads, all rates, timing support and every spatial half.

## Why the 30 March partial photo is suspect

The 30 March view qualified at only 1,278 cells. Holding net removal from the preceding interval missed 512 of those labels. We then [specified a second classification](optics.md) before examining its labels. Remove cloud, shadow, snow, fill and adjacent cloud in either mask. Use only these common pixels and require at least half of each cell's pixels. The results at the ordinary majority threshold were as follows.

| Acquisition | Common cells | QA_PIXEL wet | LEDAPS wet | Conflicting cells |
| --- | ---: | ---: | ---: | ---: |
| 14 March | 2,650 | 2,215 | 2,197 | 26 |
| 21 March | 3,024 | 2,402 | 2,376 | 28 |
| 30 March | 1,270 | 388 | 784 | 396 |
| 6 April | 2,624 | 1,706 | 1,686 | 32 |
| 22 April | 3,024 | 599 | 579 | 48 |

Across the three views spanning 30 March, restricting to cells with every pixel clear and more than two pixels from excluded marks left 517 cells. QA_PIXEL still reported 115 temporary dry reversals there. The LEDAPS flag reported zero. Over the broad views spanning 6 April the equivalent standard-mask reversal counts were three and one on 2,624 cells. The [paired record](optics.json) also shows both rate comparisons withheld. The matched 14 March and 6 April views fall below the required 90% spatial coverage.

After seeing that disagreement, we [specified a spectral test](spectral.md) using the same camera's surface reflectance. Apply the catalogue multiplier 0.0000275 and offset −0.2 to bands 2 and 5. Divide green minus shortwave infrared by their sum. Require both bands present, reflectance between zero and one and a positive sum. A positive index marks water. Check thresholds −0.10 and +0.10 separately. The [windows and calculations](spectral.json) use identical ground, viewing mask and pixel support for all methods.

At zero cutoff, the index sided with LEDAPS on **396 of 396 disagreements on 30 March**. The higher cutoff gave 395 of 396. On the surrounding dates, however, the zero-cutoff index sided with QA_PIXEL on 25 of 28 and 25 of 32 disagreements. In the 30 March window, none of 13,513 matched clear samples was excluded for out-of-range reflectance. The three-date check with extra cloud clearance gave zero temporary dry reversals under all three index cutoffs. That pattern argues for treating this particular photo as uncertain. It does not establish either quality flag or the index as ground truth. Turbidity, emergent vegetation, atmospheric correction, shadows and other optical effects can influence these measurements.

Finally we [registered a spatial intersection](overlap.md) of already issued labels and measurement conflicts. Of the original 512 constant-removal misses, three had no common support. **477 of the remaining 509 occurred where the three classifications differed.** In 395 cases both LEDAPS and the index disagreed with QA_PIXEL. At the 765 unanimously classified cells the archived estimate missed 32. At 505 cells the methods differed. If only unanimous marks are accepted as fixed, 32 to 537 errors are possible over the 1,270 common cells. This is a logical range, not a statistical confidence interval. [The same audit for all methods](overlap.json) retains the original errors. No new water level was inferred and no original mark was changed.

## Reproduction and checks

Use the project Python environment with the historical public EVENT cache from [the acquisition study](../new_hope_events_20261230/README.md), including its separate later-date LEDAPS files. Set EXTRA to a new private folder outside the repository. The following steps obtain two additional public quality files and six small surface reflectance windows using the original archive catalogue. No signed URLs are saved. Keep the cache offline for subsequent comparisons.

```bash
D=tools/validation/delta_flood_front_20261230
P=tools/validation/new_hope_events_20261230
O=tools/validation/new_hope_outlet_20261230
export PYTHONPATH="$PWD/$O:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$EXTRA"
cp "$EVENT/catalog.json" "$EXTRA/catalog.json"
PYTHONPATH="$PWD/$P:$PYTHONPATH" python "$D/extra.py" "$EXTRA"
python "$D/windows.py" "$EVENT" "$EXTRA"
```

With network access disabled, run the following.

```bash
python "$D/forward.py" "$EVENT"
python "$D/optics.py" "$EVENT" "$EXTRA"
python "$D/spectral.py" "$EVENT" "$EXTRA"
python "$D/overlap.py" "$EVENT" "$EXTRA"
python "$D/verify.py" "$EVENT"
```

The [terrain checks](verified.json) compare direct face counts against perimeter events on 216 synthetic levels and on both resolutions of the real survey. The [independent volume and issue checks](checks.json) cover 416 storage calculations and 96 isolated first leads after removing the held-out marks. Maximum volume discrepancy was below 0.000005 m³. Repeating all commands offline reproduced the recorded output bytes. The native solver and its transport budgets are outside this calculation.
