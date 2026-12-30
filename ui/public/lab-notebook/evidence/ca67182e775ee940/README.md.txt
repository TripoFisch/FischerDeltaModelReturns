# Where does the Woodland flood cross?

The low-water channel can sit below a flat surface on a terrain map. Surface water can also remain in fields after the river recedes. This experiment uses those two facts as competing explanations at USGS 11453000. It cannot infer that every wet strip is a flowing channel. It does not change any hydraulic connection or solver setting.

## Observations and separation

The [earlier surveys](../delta_flood_sections_20261230/README.md) found a maximum single-channel measurement of 275.52 m³/s and a minimum paired measurement of 509.70 m³/s. The two-path law inferred activation at 428.69 m³/s, with flood-year omissions ranging from 400.38 to 444.95. This is a tested scenario, not a field observation of the gate opening. These later surveys were made in calendar years 2015 through 2023. Only previously opened development seasons enter the checks.

The prior [Landsat 5 and station](../delta_flood_lift_20261230/sources.json), [Landsat 7](../delta_flood_drainage_20261230/sources.json) and [mapping](../delta_flood_boundary_20261230/sources.json) receipts provide URLs and source digests. The imagery covers January through May 1998, 2006 and 2011. Landsat 7 supplies only the latter two seasons. All dates and instruments were used in earlier development work. No protected period or new source acquisition enters this replay.

The 66 by 100 window uses 30 m pixels. The valid flag excludes QA_PIXEL bits 0, 1, 3, 4 and 5. Bit 7 indicates water. The alternative spectral checks compare green with near infrared and shortwave infrared over the earlier common cloud, saturation, reflectance and missing-value screen. At least 65% of the overall scene must be visible. The station discharge is the approved daily mean in m³/s. Date agreement does not establish coincidence with the satellite overpass or the hydraulic state at a field survey.

## Spatial evidence

* [Corridor](corridor.md) and [outputs](paths.json). Compare 60 m strips around the actual station, nearest mapped physical channel and nearest mapped flowline including artificial paths. Select the nearest touched pixel on each row. Missing rows and lateral jumps remain in the diagnostic. Optimize persistent wet frequency outside the target winter, with at most one column step between rows. The local search stays within ten columns of the station, the wider search within 38. A tiny tie penalty favors the gauge and smaller steps. Uniform shifts are three or ten columns, with no wrap.
* Assess Landsat 7 over the whole strip and within 150 m north and south of the gauge. Compare matching row-side positions across all strips, shifts and the joint spectral mask. Require half of the in-range pixels to survive. Each rate entry gives the number of independently visible passes, their mean wet fraction and the stricter jointly matched mean. Empty support is a missing comparison.
* [Reverse-camera check](crosscheck.md) and [outputs](reverse.json). Restrict comparisons to lower-flow scenes, then train the other camera in different winters. Require at least ten of twenty near-station row-side pairs for a given displacement. The held instrument is the sensor label. Positive differences favor the learned strip. This narrower comparison follows a failed all-method visibility screen. It is diagnostic.
* [Wet belt](wetbelt.md) and [outputs](belt.json). Sum visible water across each transverse row and take the median width. Test a connected north-south path independently, avoiding 90 m on either side of the gauge. Repeat for alternative geometry and water tests. The unmapped control removes the prior combined hydrography and mapped water mask. Treat missing pixels as dry and then as wet. A disagreement between them is unresolved. A 65% local visibility screen also applies. Counts use observed then expected states in order 00, 01, 10, 11. The first state is surface-water evidence, not observed branch flow.
* [Expansion](expansion.md) and [outputs](expansion.json). Remove water occupying a strict majority of the available lower-flow photos from other winters. Assess only pixels with at least one valid background observation. The preceding-photo control uses only the earlier clear-screened image in the same winter. Daily peaks include the current date and three or seven preceding observed days, without filling gaps. A false age flag means the uninterrupted history did not reach the prior exceedance. Rank correlations are Spearman coefficients on their own available dates.

## Terrain evidence

The [terrain source](../delta_flood_drainage_20261230/survey.json) is a hydro-flattened, one-metre USGS raster collected during 2018 and 2019. Its heights are NAVD88. The station datum has no verified relationship to those heights. Never subtract one reference from the other. Read the local change from the gauge separately. Terrain levels are rounded to centimetres.

* [Sill search](toposill.md) and [outputs](thresholds.json). A center is passable only if its entire horizontal strip is submerged. Apply a lateral moving maximum, forbid edge padding and search by bisection for the first level with a face-connected route. Check one-metre, 30 m and 60 m spans. Verify the next lower level fails. Compare west and east of the station. Exclude the entire known flat class at 3.89 m in a separate sensitivity. An absent route in that test does not prove the existence of a wall.
* [Width transfer](openingwidth.md) and [outputs](ridge.json). Add the observed local rise above the other-years opening estimate to the geometric passage threshold. Count the narrowest available transverse width across rows. This count includes disconnected water, so it only bounds potential passage. Compare with leaving the target year out of the median measured width. Only one observation fits inside the 1,310 m western sample. The shorter 910 m sample contains no complete measured width. Width outside the sample is unobserved.
* [Contact check](cutset.md) and [outputs](contacts.json). Mark centers that first become traversable at the connection threshold and belong to a through-going connected region. Test which new clusters and rows are necessary by closing them individually. Group rows for large contact sets. East is positive x and south is positive y, measured from the nearest rounded station-grid intersection. These are center positions of possible strips, not an identified bridge or bed survey. A blocked masked-flat test means the path relies on missing bed evidence.

## Offline reproduction

Use the existing numerical and geospatial project environment. L5, L7 and MAP are separate absolute paths to the prior lift, drainage and boundary study response caches. OUT is a new scratch directory. For exact replication use the version and digests in the [verification receipt](verified.json).

```bash
B=tools/validation
D=$B/delta_flood_thresholds_20261230
export PYTHONPATH="$PWD/python:$PWD/$D:$PWD/$B/delta_flood_boundary_20261230:$PWD/$B/delta_flood_drainage_20261230:$PWD/$B/delta_flood_lift_20261230:$PYTHONPATH"
python "$D/verify.py" "$L5" "$L7" "$MAP" "$OUT"
```

The verification checks source receipts, test and training separation, reachability, lower and upper observation bounds, and report digests. No raw imagery or private archive is bundled.
