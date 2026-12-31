# A broad river and a pump platform need different field checks

**Keep the common channel mean.** A local, width-sized sample reduced conductance error at Sherman Island in every eligible start. It raised average error at Tom Paine Slough and across the other 23 meters. This is a historical test of how to compare with a gauge. It changed no water, salt or existing forecast.

## What the field positions show

At the **Sacramento River near Sherman Island (SSI)** the model line lies about 297 m from the mapped position. The river itself is much wider. The [DWR terrain model](https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/d10040a8-4880-4f0e-90e7-86f57556bd9d/download/dem_delta_10m_20250312.zip) gives a contiguous span of 882 to 896 m across three static levels. The projected point is about 154 m inside the edge on the nearer side. The bed pixel at the registered coordinate reads −8.1 m NAVD88. A [USGS station inventory](https://pubs.usgs.gov/sir/2017/5058/sir20175058.pdf#page=46) independently lists the DWR coordinate. The two finer surveys we obtained stop before reaching this position. The instrument depth and active flow distribution are still unknown.

At **Tom Paine Slough near Pescadero (TPP)**, [DWR’s monitoring plan](https://resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Plan/Attachment-2---Point-Source-and-Ion-Sampling-Work-Plan.pdf#page=57) places the instrument on a pump platform at the north bank. Both [aerial sources](imagery.json) show a narrow waterway ending by the road and farm structures. This is the eastern end. The [DWR and Bureau of Reclamation report](https://www.resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Final-Report/Attachment_3_MSSModelingAssumptionsDraft_ADA.pdf#page=42) describes a separate controlled route near Sugar Cut. Its gate state cannot be read from these images or assumed from a model topology. The model ends channel 185 at node 151 and represents the Tom Paine gate on channel 194 at node 149.

The coarser survey admits the TPP comparison at +0.5 and +1 m by the prescribed one-pixel bank tolerance. Only three wet raster cells span that section. The [2 m surveys](corroboration.json) show why the location needs caution. At +0.5 m the connected span is 21 m and the marker projects about 2.53 m outside it, failing the finer grid’s one-pixel tolerance. At +1 m it is within one pixel of a 25 m span. At 0 m the axis is dry in both resolutions. These are static section probes in NAVD88. They do not establish water levels, sensor submergence or changes of gate state. The station marker on the structure is not a surveyed intake. The two fine products agree locally and may share the same underlying observations.

## Identical transport, different readings

The [earlier sampling experiment](../delta_channel_sampling_20261231/README.md) used 34 position-qualified gauges. This experiment adds a connected-section test using the official [Delta elevation datasets](https://catalog.data.gov/dataset/san-francisco-bay-and-sacramento-san-joaquin-delta-dem-for-modeling-version-4-3). The primary plane leaves 25 qualifying locations with 170,939 observations. The other nine either lack water at the channel line or place the instrument outside its contiguous section. No nearby channel substitutes for a rejected section.

Each row reports the mean station-start RMS in µS/cm on the same measured instants. An instrument may have fewer than six adequately observed starts. The local footprint averages intersecting cell volumes over a distance of one surveyed width centered on the independently mapped position and bounded by that channel. It is a mixing-length sensitivity. It does not claim that the equipment literally averages this distance.

| Locations | Cases | Channel | Cell at mapped position | Local footprint | Footprint wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sherman Island | 5 | 996.72 | 778.09 | 779.68 | 5 |
| Tom Paine | 5 | 368.39 | 369.99 | 369.99 | 3 |
| Other 23 meters | 122 | 369.43 | 386.60 | 389.00 | 37 |
| All accepted | 132 | 393.15 | 400.80 | 403.08 | 45 |
| Only wet marker pixels | 111 | 381.36 | 389.22 | 391.69 | 39 |
| Reserved sites | 18 | 474.46 | 587.25 | 598.81 | 3 |

At the 23 other sites, variation within 25-hour periods rose from 195.10 to 198.49. The local footprint increased RMS by more than 5% in 22 of 132 cases. The low plane gave 394.13 to 403.89 on 127 cases, and the high plane 393.15 to 403.09 on 132. The separate, stricter comparison with a wet marker pixel also lost. See [all cases](section-errors.csv) and the [grouped summary](scores.json).

The added terrain screen retains nine of the original 12 direct DSM2 comparisons. These are Antioch, Jersey Point and Bacon Island over the three matched starts. The original channel averaged 447.21 against DSM2 QUAL at 571.60, winning six cases. The local footprint averaged 591.06 and lost all nine. These are different subsets from the earlier 12-case study. Neither of the two focus sites has a matching DSM2 trace here.

## Terminal forcing matters

The [archived inputs and flows](section-lock.json) show a constant model source of 0.08495 m³/s (3 cubic feet per second) entering terminal node 151. Daily DeltaCD drain conductance is assigned to that source in the matched package's `run/qual_ec.inp`. Diversion and seepage vary. During the August 19 start the net terminal flow points into channel 185 in 1,821 of 4,032 five-minute intervals. The other intervals draw water from that channel. In two starts the net flow always points toward the terminal. The balance closes within 0.00001 m³/s. These are modeled source terms, not field measurements of the pump or gate. Before adjusting a sampling rule, independently verify how terminal drainage and irrigation demand are apportioned. Do not replace the 3 cfs input based solely on a fit to a nearby conductivity reading.

## Reproduction

The [survey](survey.json) compares the original channel identities in both field versions. Positions are mapped along the same line in NAD83 UTM 10N. The tangent is a local 100 m chord shortened at the reach ends. Bed transects follow its normal to both sides. Stop at the first dry or unknown terrain pixel. Require at least three distinct terrain cells across the connected wet span and a point within one native pixel of its edge. Sub-pixel sampling resolves line intersections and does not add survey resolution.

Original [California NAIP](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer) and USGS Imagery Only JPEGs remain outside the repository. The receipt retains bounding coordinates, times and hashes. These static references are for visual inspection only. The standard public catalog archive redirects worked via curl. Python’s initial download client returned an error on those redirects. The 2 m files serve as additional evidence only, preserving the registered 10 m station screen.

Use the same trusted research environment and paths as the earlier test. Supply the archived field directory as `CYCLE`, the DWR 10 m zip as `DEM`, the preceding six locked field traces as `ORIGINAL`, and disposable working directories. The private acquisition requires curl, Pillow, pyproj and rasterio. Do not replace a previous lock.

```sh
export PYTHONPATH=python
study=tools/validation/delta_survey_sections_20261231
python "$study/checks.py"
python "$study/sections.py" "$CYCLE" "$DEM" "$WORK/survey.json"
python "$study/aerial_sections.py" "$WORK/aerial"
python "$study/fine_sources.py" "$WORK/fine"
python "$study/fine_sources.py" "$WORK/extra" --extra
python "$study/fine_sections.py" "$CYCLE" "$WORK/survey.json" "$WORK/fine" "$WORK/extra" "$WORK/corroboration.json"
python "$study/footprint.py" "$ARCHIVE" "$ORIGINAL" "$WORK/survey.json" "$WORK/physical"
python "$study/scores.py" "$ARCHIVE" "$ORIGINAL" "$WORK/survey.json" "$WORK/physical" "$QUAL_PACKAGE" "$WORK/results"
```

Run `python tools/validation/delta_survey_sections_20261231/audit.py` for consistency checks using the published files only. The six replays retain every preceding channel and assigned-cell estimate as well as each terminal transport residual. The measurement comparison verifies all 53 files in the shared forcing package again. These windows have been examined repeatedly. No result establishes prospective forecast skill.
