# Published flow-field format, version 1.3

Semantics reviewed 5 December 2026: `certainty` is a hand-set display weight,
not calibrated probability. Model history is not a measurement. Missing field
values remain NaN; exact-time samples do not depend on a missing neighboring
sample, and misaligned or differently sized day grids are rejected. Missing EC
must remain missing after salinity conversion. These clarify existing field
meanings and correct readers; no wire-format version change is required.

The model runner writes this format and the compute engine reads it (specification sections 4.2 and 8.3). It names no place: every region and every model kind uses it unchanged.

Only this format carries a version number (specification section 4.3). A reader refuses a file whose major version it does not know, rather than misreading it. The viewer's reader declares the JSON half in `ui/src/compute-interface/format.ts` and checks index.json's `format` and `format_version` there before reading anything else.

## Files

For one region and one model cycle:

```
<cycle>/
  index.json                  what is published, and how certain it is
  geometry/<reach>.json       where each reach's elements lie
  <reach>/<YYYY-MM-DD>.fdf    one binary field file per reach per day
  <reach>/<YYYY-MM-DD>.*.fdf  a reach's other field files that day: .quality, .nodes, .links, .layers, .views, .wind
  <reach>/exchange.json       a mesh reach's exchange at its mouth, worked out nightly (fdmr_runner.exchange)
  <reach>/waves.json          a mesh reach's waves and their Stokes drift (fdmr_runner.bay, fdmr_runner.coast)
  overlays.json               the map's stations and structures, and the checks against them (fdmr_runner.overlays)
  fishing.json                the sturgeon forecast (fdmr_plugins.biology.fishing)
  blooms.json                 the bloom forecast (fdmr_plugins.biology.blooms)
  flood.json                  the water against its flood stages (fdmr_runner.flood)
  charts.json                 the region's charted features, copied from its region data (tools/enc.py)
  flood_land.json             the land beside the water, copied from the region (fdmr_runner.flood_build)
  places.json                 the kind of place each network's channels and pools are (fdmr_runner.publish places_json)
  spills.json                 the region's places to start a spill at sea and its named beaches (spills.toml)
  unmodelled_water.json       water no reach carries, for grey dots (fdmr_runner.water_audit)
  display_water.json          optional cartographic water support for ambient symbols; not model geometry
  skill.json                  the prediction ledger's scores (fdmr_runner.ledger)
  shadow.json                 our own solver beside DSM2's HYDRO (fdmr_runner.shadow)
  versions/<id>/              another model version of the same cycle, itself laid out as a whole cycle (Model versions, below)
```

Each is described below. Every file but index.json, the geometry and the field files is optional: a cycle has it only where the region is set up for it, and a hindcast has none of the JSON files after `geometry/`. Beside the cycles are `current`, a link to the newest, `assumptions.html`, the region's record of its assumptions, and `nightly/`, the nightly logs.

A what-if is a full set of forecast days under `whatif/<name>/`, sharing the main cycle's past days.

## index.json

An optional `display_water` path names a schema-1 JSON asset with
`scope: "display-only"`, target `reaches`, `coverage_bbox: [west,south,east,north]`,
a GeoJSON `FeatureCollection` of Polygon/MultiPolygon water (including holes),
and a `provenance` object. Non-target reaches retain their existing display.
Target positions outside coverage or outside supported water are unsupported;
the viewer omits only ambient symbols and reports the count. A failed required
asset load also suppresses ambient symbols visibly. Network symbols retain
their along-channel fraction and use the wet interval containing the original
centreline, capped by the existing width; an unsupported centreline is never
moved to nearby water. Mesh parcel state and actual tracer positions are not
relocated or hidden. Hydraulic widths, volumes, currents and mass are unchanged.
Optional `unmodelled_connections` contain `{reach,lon,lat,name,detail}` labels;
they describe a boundary input without creating an upstream channel.

Region assets are reviewed snapshots in `regions/<region>/display_water.json`.
Refresh them from the region's documented basemap source, retain tile/archive
hashes, preserve holes, and repeat representative land/water and full target
coverage checks. They are not authoritative model wet masks. A malformed
configured asset aborts cycle publication; the prior complete cycle remains.
A river-only hindcast omits this asset when none of its target reaches is in
that replay. The asset is still validated, and live cycles or partially
represented masks still reject missing target reaches.

The Rhine sea uses the provider's separate static binary sea mask at depth
0 m, intersected with finite positive bathymetry and explicit ownership
exclusions. Positive bathymetry alone does not establish sea support. Its grid
cache records settings and exact source/grid hashes; legacy caches are rebuilt.
Every cycle rebuilds mesh indices and field arrays together. Horizontal and
vertical coordinate mismatches, or nonfinite fields on retained mesh nodes,
refuse publication. This approximately 1.5–2 km provider domain does not resolve
narrow waterways or establish that every enclosed water body is modeled.

Network-to-mesh handoffs also report `support` (`supported`, `partial` or
`unsupported`), `unsupported` records `{channel, element?, reason}`, and
`support_provenance`. A region may name `expected_channels` in its handoff
declaration so losing one mouth is detected even when another still connects.
Missing interfaces add an index problem and degraded status; metadata never
creates a cut or moves an endpoint. At an unconnected external outlet, the
network accounts outward parcels in `to_sea`, meaning out of that network,
not arrival in an unconnected receiving mesh.

```json
{
  "format": "fdmr-flow-field",
  "format_version": [1, 2],
  "region": "sf-bay-delta",
  "cycle": "2026-11-25T06:00Z",
  "created": "2026-11-25T06:41:12Z",
  "time": { "start": "2026-11-11T06:00Z", "step_s": 900, "days": ["2026-11-11", "..."] },
  "now": "2026-11-25T06:00Z",
  "data_age_s": { "usgs": 1800 },
  "forecast_fetch_age_s": { "cnrfc": 9000 },
  "reaches": [
    {
      "id": "river",
      "kind": "river-routing",
      "dims": 1,
      "elements": 412,
      "layers": 1,
      "fields": ["velocity", "volume", "level", "temperature", "salinity"],
      "certainty": [1.0, 1.0, "... one value per time step"]
    }
  ],
  "status": "ok"
}
```

`certainty` has one value per published time step, from 1 down toward 0 (specification section 8.2).

A new Delta reach may carry schema-1 `forecast_coverage` (#267). Its
`request` declares UTC `origin_utc_s`, `duration_s`, `target_step_s` and the
closed future target set `(origin, origin + duration]`. The origin is the
reach's existing `now`, not an invented publication, fetch or provider issue
clock. `fields.flow` and `fields.ec` separately report native inclusive axes,
written FDF axes, their intersection, missing target intervals and missing-tail
seconds. A right-open FDF window can omit the final requested native record;
an EC header padded past its native output does not supply those EC targets.
Overlapping published target records are ambiguous and counted as missing.

This metadata has `scope: "record-extent-only"` and covers channel fields,
not reservoir/node fields. `finite_values: "not_assessed"`,
`source_validity: "unknown"` and `input_available_by: null` remain explicit:
shape/header extent does not establish usable values, provider coverage or
causal availability. `record_extent_status` is `complete`, `partial` or
`unknown` when inspection fails. Ordinary partial products add an existing
`problems` entry and retain their numerical bounds and field bytes; the pure
assessor's explicit strict mode refuses missing record extents only. It is
not a complete prospective-issuance gate. Longer carriers and per-source
validity remain open work in [issue 267](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/267).

A reach may also carry schema-1 `forcing_coverage` (`scope: "per-source-forcing-policy"`, #267). Over the same origin-relative UTC `Window`, each named stream (`hydrodynamics`, `baroclinic_scalars`, or pre-fill gauge/weather inputs) records contiguous target segments and counts across `supplied*`, `interpolated`, `extended`, `held_gap`, `held_tail`, `repeated`, `climatology`, and `missing`, together with `continuous_supplied_horizon_s` and `last_supplied_target_utc_s`. Top-level `forcing_status` is `fully_supplied` only when every target has genuine supplied forcing; horizons carried by harmonic extension, terminal holds, or diurnal weather repeats report `extended_or_held`.

`data_age_s`: for each source of measurements (keyed by the gauges' own
sources: `usgs`, `rws`, ...), seconds from the newest reading the cycle used
to when the index was written. `forecast_fetch_age_s`: for each source of
river forecasts (`cnrfc`, `rws`), seconds since the oldest of the forecasts
used was fetched; the agencies' own issue times are not kept. A cycle is
version 1.3 when a mesh reach publishes its currents in views, 1.2 when a reach publishes fields in layers, 1.1 when it writes
handoffs or a reach of its own time axis or of another dimension, else 1.0.

**Version 1.1** adds two things, both additive, so a 1.0 reader still reads every 1.0 reach:

- A reach may carry its own `time` block, laid out like the top-level one, and its own `now`. This is for a reach published on its own schedule. For example, the Delta's DSM2 run happens every 6 hours while the river runs hourly. A reach without one uses the top-level `time`.
- A reach may be a network (`"network": true`); its geometry is described below.

**Version 1.2** adds one thing, also additive: a mesh reach's fields in layers over the depth as well as depth-averaged (issue #122). Its entry carries

```json
"layered": { "file": "layers", "scheme": "sigma", "bounds": [0.0, 0.333333, 0.666667, 1.0],
             "names": ["surface", "middle", "bed"], "fields": ["temperature", "salinity"], "days": ["2026-11-14", "..."] }
```

`bounds` are the layers' interfaces as fractions of the local water depth, the surface 0 to the bed 1, so each layer's place at a node is its fraction of `depth_m` plus that hour's `level`. `names` names each layer, surface first. Each day in `days` has `<day>.layers.fdf`, a 3D field file (dims 3, `layers` the number of layers, elements the mesh's nodes) holding `fields` per layer. Each layer is the overlap-weighted mean of the source model's own layers within it (conservative remapping, Jones 1999, ref:jones1999; `fdmr_plugins.layers`, the maths register's `layer-remap` part, law `conservative-overlap`). The layers are corrected as the depth means are, with no layer taken below zero salinity, so the layers' thickness-weighted mean is the depth-averaged field in `<day>.quality.fdf`. A reader that does not use layers reads the reach as before.

**Version 1.3** adds one thing, also additive: a mesh reach's currents in views over the depth (issue #111), so that what floats, dissolves or sinks moves on the current where it is. Its entry carries

```json
"views": { "file": "views", "names": ["surface", "bed"], "fields": ["u", "v"], "days": ["2026-11-14", "..."],
           "surface_m": 2.0, "bed": "the source model's bottom layer" }
```

Each day in `days` has `<day>.views.fdf`, a 3D field file (dims 3, `layers` 2, elements the mesh's nodes) holding `u` and `v` (m/s) in each view, the surface view first. The surface view is the thickness-weighted mean of the source model's layers within the top `surface_m` metres, or its top layer where that is thicker (in water shallower than `surface_m`, the whole depth); the near-bed view is its bottom layer. Each is averaged over a node's patch as the depth mean is, and corrected at a join by the same depth-uniform added flow (`fdmr_plugins.fvcom.fields`). The depth mean stays the reach's own `<day>.fdf`. Days past the source model's own forecast have no views: a reader moves every parcel there on the depth mean. A reader that does not use views reads the reach as before. Temperature and salinity by depth are the reach's `layered` fields.

**Checks published with a reach.** A reach entry may also carry how its model compared with measurements this cycle, for anyone to read. A reader that does not use them ignores them.

- `vertical_checks` (a network reach whose water carries salt, #181; fdmr_plugins.stratification): where its block's declared vertical profile breaks. `law` (`estuarine-richardson`), `assumed` (its block's `laws.vertical`, or `none declared`), `thresholds` (`well_mixed_below` 0.08, `stratified_above` 0.8, `fresh_psu` 0.5), `window_h` (24.84: Ri_E is worked out over a lunar day centred on each step), `stratified_steps` and `partly_mixed_steps` (channel-steps over the published window), `stratified` (where the block assumes `well-mixed`: each channel's runs of steps above 0.8, `channel`, `from`, `to`, `steps`, `ri_e_max`, null where past measure), `seams` (salt above 0.5 psu within one tidal excursion of a junction whose other side carries no salt or one layer: `port`, `node`, `joins`, `why`, `from`, `to`, `steps`, `salinity_max`, and `channels`, those it reached over the run) and `flagged`. Each list holds at most 200, the longest first. The network's quality file carries `ri_e` (below).
- `station_checks` (a network built from open data, fdmr_runner.network_run): over the run's last 7 days, the model at each of the network's stations against its 10-minute readings: `site`; for a level station `level_readings`, `level_rmse_m`, `level_bias_m` (model less measured, m on the network's datum) and `range_ratio` (the daily high less low, model over measured), and for each other model the station names (its `[[stations]]` `beside`, #194), an object under that model's name: `readings` (those its own series covers), `rmse_tide_m` and `ours_rmse_tide_m` (its and our RMS difference from them, each series' own mean taken off), `range_ratio` (its daily range over the measured) and `offset_m` (its mean less the readings', which holds the difference of datums where its own is not stated); for a chloride station `chloride_readings`, `chloride_median_measured` and `chloride_median_model` (mg/L). Its entry also carries `run`: the solver's `seconds`, `steps`, `dt_s`, `from` (the run's start, before the published window: it settles there) and `barrier_closings` (each storm barrier's closings in the run). The network's geometry names each element and junction (`name`, the network file's ids).
- `net_checks` (a network reach): for each gauge, the model's net flow (its flow through the gauge's channel, Godin-filtered) against the gauge's own tidally filtered flow, as daily means over the last 14 days. Each entry has `name`, `site`, `channel`, `days`, `measured_mean`, `model_mean`, `mean_difference` and `daily_mae`, in m³/s, and `measures`: `filtered`, the standard measures of the daily pairs (fdmr_plugins.measures.standard, modelled less observed; #132).
- Inside the private solver output, `sediment_diagnostic` optionally points to `<reach>/sediment-pairs.json` for an operated Delta experiment. Cycle assembly excludes this file, its link and the `point_samples` status from both the reach index and `shadow.json` in all versions. Schema 1 has UTC `issue` and `start`, `step_s`, `unit`, `method` and `stations`. Each station has a site, source, observed parameter, channel, distance in metres and aligned model arrays `point` and `mean` in mg/L. The point interpolates between cell centres and holds the nearest value out to the channel ends. The mean is the existing volume average. Both are model estimates. Neither array contains a measured sediment concentration. This diagnostic leaves map fields and scoring history unchanged.
- The public worker displays `ssc` independently. For a release that can bind to sediment it also needs `bed_mud` and `erosion` in `quality_fields`, a positive finite `sediment.settling_velocity_m_s` and the channel width. Without those inputs it uses the dissolved approximation. Even with them, binding depends on the concentration at release.
- The private `operated-quality.json` input can record `weather_support` by weather variable. Each entry stores whether a forecast was supplied, the count of usable quarter hours in the week through issue and the age of the last usable value in steps. The experimental weekly heat option requires all five fields, at least 90% support each, an age of at most six hours, flat extensions and no forecast. Older packets keep the original heat calculation.
- A geometry pool flagged `floodplain_cell` uses current stored volume divided by area to determine inundation. The viewer draws moving water above 0.01 m, independently of the permanent shoreline. When volumes are absent it draws no inundation. It does not assign a channel speed to a storage cell.
- For network particle transfers, both endpoints of an interval must have support in the node data before a change of pool volume can drive a transfer. The routing code splits steps at the limits of that support. It does not turn the difference across a missing interval into a sudden outflow. Network particle fields are checked at the requested time, including when a field first appears on a later day. The general series reader and ordinary channel, river and mesh motion keep their existing hold policies.
- `sediment_checks` (a network reach with a sediment run): for each station, the model's SSC at the station's channel against the station's turbidity turned into SSC through its part of the region's relation (`relation`), over the last 14 days: `name`, `site`, `channel`, `hours`, `measured_mean`, `model_mean`, `instant_mae`, `tidal_mae` (25-hour means), `measured_range`, in mg/L (`unit`), and `measures` (fdmr_plugins.measures.compare, modelled less observed, #132): the standard measures `raw` and, apart, `filtered` (Godin's filter, ref:godin1972), and `timing` (the lag of best cross-correlation, s, positive where the model is late).
- `overlap` (a mesh reach fed by a network): both models' flow across the join before correction. It gives `net` (the mean) and `tidal` (the standard deviation about it), in m³/s.
- `outflow_correction` (the same): what was added to the mesh's currents so that its flow through the join by each crossing matches the network's flow in that channel at every hour. `crossings` gives, per crossing, both models' net and tidal flow before the correction, their correlation and `opposite_share` (how often they ran opposite ways); the totals are as below. It gives both models' net flow and tide size before the correction (`noaa_net`, `dsm2_net`, `noaa_tidal`, `dsm2_tidal`, `tidal_correlation`), the flow added (`added_mean`, `added_range`) and the largest hourly miss left (`largest_miss`), in m³/s.
- `outflow_checks` (a mesh reach fed by a network): the network's net outflow across the join, as daily means, against each measured outflow. Each has `name`, `site`, and `all`, `dry` and `wet`, each with `days`, `model_mean`, `measured_mean` and `difference` (m³/s). A dry day is one with no rain running off.
- `quality_seam` (a mesh reach fed by a network): for `salinity` and `temperature`, the mean step across each crossing of the join (network less mesh, absolute) before and after the mesh's values are made to meet the network's there (`step_before`, `step_after`, one per crossing in the join's order).
- `quality_correction` (a mesh reach): for `salinity` and `temperature`, each station's mean misfit before correction (measured less modelled) and `left_out`, the mean miss at that station when the correction is made from the other stations alone; plus `measured_to`, the last measured day. A station marked `check_only` steers nothing; its `left_out` is the miss of the correction made from all the others, an independent check.
- `currents_check` (a mesh reach): the mesh's currents against high-frequency radar's measured surface currents (and, where the reach publishes views, `surface_view`: the same for its surface view, which is what the radar sees; issue #111), every past hour both have, at each radar cell with data at least half the hours and a mesh node within `near_m`: `cells`, `hours`, `pairs`, both mean speeds (m/s), the RMS of the vector difference, and the complex correlation (Kundu 1976): its magnitude (`correlation`, 0 to 1) and `veering_deg`, the angle the mesh's currents turn from the radar's, anticlockwise. The radar measures the top metre or so; the mesh's currents are depth-averaged. A coastal reach's check (#150) also gives, for the whole and each region, `radar_mean` and `mesh_mean` (the mean current over the pairs, east and north, m/s) and `demeaned` (`rms_difference`, `correlation`, `veering_deg` with each radar cell's own mean taken out of both the radar's and the model's currents, so that a steady offset between them shows as one: it lowers `correlation` but not `demeaned.correlation`); and `top_level`, the same scores for the source model's own top level, about the depth the radar sees, before the join's correction, beside those of the water carried, which is published.
- `bed_checks` (a mesh reach with layers): salinity near the bed, the mesh's bed layer against each correction station's sensor near the bed (CDEC's `specific_conductance_bottom`, USGS's lower sensor; conductance turned to salinity by PSS-78), day by day over the past days both have: `name`, `site`, `days`, `measured_bed`, `model_bed` and `bed_difference` (model less measured, psu), and the depth mean beside it (`model_mean`, `mean_difference`).
- `exchange` (a mesh reach with `exchange.toml`, issue #110): the name of a file in the reach's own folder, `<reach>/exchange.json`, worked out each night from the reach's published fields by parcel runs (`fdmr_runner.exchange`): `mouth` (the line across it), `from`, `to` and `views` (the fields used); `tides`, each ebb's `ebb_start`, `ebb_end`, `ebb_volume_m3`, `parcels` and `returned` (the share of its water back inside at the end of each of the next floods), with `tidal_range_m` and, where measured, `outflow_m3s` and `alongshore_wind_ms`; where the runs are joined to other reaches (`joined`, their ids, exchange.toml `join`, issue #161), the same ebb's `returned_alone`, on the reach alone with the same seeds, the difference being the joined reaches' share of the water that returns; `catchment` (where each flood's water was `lags_h` hours before it crossed: `share` by lag, a list of `[node, share]`, and the shares `beyond_open_sea` and `from_other_reach`); `age` (per bay: the shares of its water traced back to the sea, to another reach, or older than the record, and `age_from_sea_days`, over `record_days`: the published days and, with exchange.toml [age] `record_days`, the reach runner's archive before them, issue #167); `timescales` (issue #197, with exchange.toml [timescales]): water released at high water at spring and at neap tide from points `spacing_m` apart over the estuary, `per_point` parcels each, run on to the end of the record; for each `tide`, its `release`, `tidal_day_range_m`, `run_days` and `parcels`, and for the estuary (`estuary`) and each bay (`bays`: `in_the_bay` for the water released in it, `in_the_estuary` for the same water in the whole estuary): the shares that `left`, `returned`, are `still_inside` and `in_the_water`, `residence_days` (from first coming in to first leaving: `p25`, `median`, `p75`, null where it falls among the water not yet gone, and `mean_at_least`, that water counted to the end of the run), `exposure_days` (all the time inside, returns included, so far: `p25`, `median`, `p75`, `mean`) and `return_coefficient`; and `points`, one list per release point, its `point_fields`: `lon`, `lat`, the median residence and exposure times (days) of its water in the estuary, its return coefficient, and the share still inside at the end; and `salinity_check` (per bay: the ocean's share from salinity beside the parcels' share traced to the sea, and their `misfit`).
- `timescales` (a network reach whose region has `network_timescales.toml`, issue #197): the name of a file in the reach's own folder, `<reach>/timescales.json`, worked out each night from the reach's published flows by parcel runs (`fdmr_runner.network_timescales`). It holds `areas` (their names; a channel lies in an area when the middle of its line does), `spacing_m`, `per_point`, `tide_at` (where the tide is read, lon and lat), `point_fields` and `tides`. Each tide (`spring`, then `neap`: the high waters whose tidal day has the largest and the smallest range at `tide_at`) gives:
  - `release` (that high water), `tidal_day_range_m`, `run_days` (the same for both tides) and `parcels`;
  - `areas`: each area's `points` and `scales`, as `exchange.json`'s `timescales` give them (`left`, `returned`, `still_inside`, `in_the_water`, `residence_days`, `exposure_days`, `return_coefficient`);
  - `points`: one list per release point, its `point_fields` (`lon`, `lat`, the median residence and exposure times of its water in its area in days, its return coefficient, and the share still inside at the end).
  `why` says why there are no tides, where there are none.
- `wind` (a mesh reach, issue #114): `file` "wind", `fields` (`wind_u`, `wind_v`, m/s at 10 m) and `days`: each day's `<day>.wind.fdf` (2D, the mesh's nodes), the wind the source model was driven by, for what floats (its windage). Past the days listed there is none: a floating parcel then moves with the current alone.
- `waves` (a mesh reach, issue #114): the name of a file in the reach's own folder, `<reach>/waves.json`: hourly from `t0` (`step_s`), `hs_m`, `period_s`, `from_deg` and `source` (`buoy`, measured, or `forecast`), and the surface Stokes drift they give, `stokes_u` and `stokes_v` (m/s, east and north; Kenyon 1969); `nodes`, the mesh's nodes where it applies (the sea's side of the mouth; on an open coast, every node). A floating parcel moves with it there.
- `level_checks` (a mesh reach): the mesh's water level at the node nearest each tide station against the station's, every past hour both have, each series about its own mean since their datums differ: `name`, `site`, `node_m` (the node's distance from the station), `hours`, `model_sd` and `measured_sd` (the size of the tide, m), `correlation`, `rms_difference` (m) and `mean_difference` (datum and bias together, m).
- `extension_check` (a mesh reach whose extension has a wind term): the wind term judged on the last `test_days` of the archive, held out of the fit: for `u`, `v` and `level`, the median share of each node's variance explained `with_wind` and `without_wind`, and `gain_p90`, the 90th percentile over the nodes of the gain; `memory_h`, the wind's memory used, and `other_memories`, the same scores for the others tried.
- `swot_checks` (a river reach): the river's published widths against the SWOT satellite's measured widths over the last 60 days, per SWORD reach (`id`, `km`, `passes`, `swot_width`, `model_width`, m), `pass_quality` counts (`good`, `suspect`, `unknown`) and the `median_ratio` of model to SWOT (null if no positive observed width). `support` explicitly identifies the 60-day reach median versus a representative-flow model element. This is geometry screening, not pass-time width or water-level validation. Older unqualified observations remain unknown; they are not relabeled good. New SWOT values retain a JSON `swot-pass-1` qualifier with original QC, uncertainty, pass/product/SWORD identity, granule times and source CSV hash. The immutable CSV is kept beside the store under `swot/`. Version D WSE uses the mean-tide EGM2008 geoid; no national-datum transformation or assimilation is implied. Signed slope is stored in m/m.

The cycle's `spills.json` (where the region has `spills.toml`; issue #114) is the region's places to start a spill at sea, for the map's menu: `sites`, each with `name`, `lon`, `lat` and `source`; and `beaches` (`name`, `gnis`, `lon`, `lat`) with `near_m`: a parcel that first strands within `near_m` of one has reached it. Named in `index.json` as `spills`.

The cycle's `unmodelled_water.json` (where the region has an `uncovered_water.json` from the coverage audit, `fdmr_runner.water_audit`; issue #117) is water no reach carries, for the map to show as grey dots so that it is not taken for dry land: `points`, a list of `[lon, lat]`, about one for each 10 ha of each uncovered area of 5 ha or more and of each piece of the sea inside the coastline that no reach covers; `built`, the audit's date; and `attribution` (OpenStreetMap's). Named in `index.json` as `unmodelled_water`.

The cycle's `fishing.json` (where the region has `fishing.toml`; `fdmr_plugins.biology.fishing`) is the sturgeon forecast: for each forecast day (`days`), per species, how closely each place's forecast water matches the conditions where that fish is usually found (scores 0-100), or the flagged elements, of each listed reach, with `rules`, the region's rules as applied. It says where the conditions match, not that they bring the fish. `species` gives each by its key in fishing.toml, with `name`, `status`, `kind` (`target` or `protected`) and its `days`. A target species is scored by its season (the month's share of catch, `monthly_catch_percent`, or its factor, `monthly_season`, each over the largest month's, or 1 in its months; 0 in a closed month and after `season_last_day`) times its salinity and temperature bands, each where it has them; a river reach, which publishes no salinity, is fresh water. A protected species is flagged in its months and temperature range, and its salinity range where it has one. A target species' day has `season`, `closed`, `reaches` (reach id: a score per element, null where the model has no salinity), `best` (up to ten places: `reach`, `element`, `score`, `salinity`, `temperature`, `lon`, `lat`), `best_score`, `places_at_best`, `outside_caught_temperature` (reach id: how many elements) and `migration` (rivers whose day's mean flow at their end rose by the rule's amount: `reach`, `flow_m3s`, `rise_m3s`). A protected species' day has `in_season` and `reaches` (reach id: the elements flagged).

The cycle's `flood.json` (index `flood`, where the region has `flood_stages.toml`; `fdmr_runner.flood`, issue #48) sets the water against its published flood stages. `generated_for_cycle` and `now` are the cycle's; `categories` names the categories, 0 to 4 (`below`, `action`, `minor`, `moderate`, `major`); `stretch_m` is how far along the water a gauge's stages stand for. `gauges`: each gauge with stages (`id`, `source`, `name`, `lon`, `lat`, `reaches`, `datum`, `url`, `read`), its `stages_m` (by category: `action`, `minor` (flood stage), `moderate`, `major`; m on its own datum) and, where they were published in feet, `stages_ft` as published, `model` (the model at the gauge's own element on each reach: `reach`, `element`, `how`, `now` and `peak`, as below) and, for a gauge naming a measuring station, `measured` (`t`, `level_m`, `category`). A gauge on no reach (`reaches` empty, such as the Bay's tide stations, whose levels are NOAA's) is set against its own measured level only. `stretches`: each model element a gauge's stages stand for (within `stretch_m` of it along the water, the nearest gauge's): `gauge`, `reach`, `element`, `distance_m`, `how` (`rating`: a river's flow through the gauge's published rating; `level`: a network's level on the gauge's datum), `t0` and `step_s` (the reach's own steps), `category` as `[step, category]` at each change (0 below every stage, 1 action, 2 minor, 3 moderate, 4 major, -1 not known), `now` (`stage_m` on the gauge's datum, null below its rating's range, and `category`) and `peak` (the forecast's highest: `t`, `stage_m`, `category`, `beyond_rating` where the flow is above the rating's top, so the stage is a least value), and `beyond_rating_steps`, how many steps are so. `land` (with the region's `flood_land.json`): `file`, the land overlay copied beside the index, and `cells`, each cell of it (`cell`, its place in the file's `cells`) that is ever lower than the water beside a stretch over flood stage, with `t0`, `step_s` and `steps`, the `[first, last + 1)` steps when it is. `gaps`: each gauge or reach not compared, and why. `flood_land.json` (fdmr_runner.flood_build): `gauges` and `reaches` (names), `elements` (each reach's element count when built: the file holds only for that geometry), `band_m`, `land_m` and `cells`, each `[gauge, reach, element, ground_m, west, south, east, north]`: a box of land beside that stretch element, its ground (USGS 3DEP, m NAVD88) rounded up to `band_m`. It is a map of ground height beside the water, not a flood forecast.

The cycle's `places.json` (index `places`, where the region has `places.toml`; `fdmr_runner.publish.places_json`, issue #32) gives, per network reach, the kind of place its channels are (`channels`) and each pool's (`pools`, by pool id), as the substance library's kinds of place (`substances/places.toml`: `channel`, `tidal-wetland`, `flooded-island`, `forebay`), at which a released substance is taken up at its own areal rate; and `burial`, how fast what settles in its pools is buried: `accretion_m_s`, the bed's accretion, and `mixed_m`, the depth of its mixed surface layer.

The cycle's `blooms.json` (where the region has `blooms.toml`; `fdmr_plugins.biology.blooms`) is the cyanobacteria bloom forecast (issue #28): `days`, each with `date`, `reaches` (reach id: a class per element, 0 unlikely, 1 possible, 2 likely, -1 where the model has no temperature or salinity), `counts` (reach id: how many elements in each class) and `warmest` (up to ten places favouring a bloom, warmest first: `reach`, `element`, `class`, `temperature`, `salinity`, `lon`, `lat`); with `rules`, the region's rules as applied.

The cycle's `overlays.json` lists the map's stations, from any agency (`source`): each with its latest readings and, where a model covers it (a network's channel, a river's element or a mesh's node within 1 km; `model_reach`, `model_km`), that model's value beside each reading, and `checks`: its readings over the last 14 days against that model's at the same moments (`readings`, `mean_misfit`, `rms_misfit`, measured less modelled), and `measures` (#132): fdmr_plugins.measures.compare_readings, the pairs put on regular steps of the readings' own spacing (`step_s`), the standard measures `raw` and, apart, `filtered` (Godin's filter), and `timing`, modelled less observed. `isohalines` (X2) gives, for each axis overlays.toml sets on a network, where along it (`km`, hourly from `t0`) the tidally averaged field first falls below its `threshold` walking up from the sea (fdmr_runner.isohaline; `outside` where it is beyond the axis), the axis itself and its `anchors`, and with a `check`, the crossings the stations measured each day against the model's daily mean (`mean_difference_km`, `largest_difference_km`). Each station needs at least 18 different hours of finite readings in its local reporting day. Values within each hour have equal weight. At the first downward crossing the two gauges must share at least 18 hours and still bracket the threshold over those hours. A gap before the crossing or an unsupported bracket yields `km: null` and `outside: "missing"`. Only days with both positions enter the differences. `landmarks` are named places, each with the nearest model element within 1 km (`model`: `reach`, `element`, `km`). `units` gives each station parameter's unit. With overlays.toml's `[water_extent]`, `water_extent` (fdmr_runner.water_extent, issue #14) gives, per radar pass and area, how much the radar's water map (OPERA DSWx-S1, 30 m) saw, how much was water, and how much was new: water where, in the same season of earlier years, there was water less than `new_below` of the time. Each structure lists its latest `readings` (a series named in its `daily` list is the daily one, allowed three days); a dam with `storage_report` adds `storage`: `capacity_m3` and `average_m3` (the historical average for the date, from DWR's daily reservoir report) and, against its own storage reading, `percent_full` and `percent_of_average`; a dam with `snow` adds, per basin group, `group`, `site`, `stations`, `swe_mm` (the group's mean of DWR's reviewed snow sensor values), `percent_april1` (their total against their April 1 averages' total) and `change_7d_mm`. With overlays.toml's `[satellite_temperature]`, `satellite_temperature` gives the water-surface temperature seen from orbit (ECOSTRESS, 70 m) over its last `days`: `passes`, `newest`, `stations` (each station's reading nearest a pass, within 30 minutes, against the satellite at the nearest pixel whose eight neighbours are all clear water: `pairs`, `mean_difference`, `rms_difference`, overall and `per_station`), and `models`, per reach, each channel, element or node whose points fall on such pixels at a pass inside the reach's time axis (`places`, `pairs`, `mean_difference`, `rms_difference`). Differences are the satellite less the station or the model; the satellite sees the water's skin. With region.toml's `[river_temperature.land]`, `land_temperature` sets the land along each river against the land at the airport whose weather that stretch takes (fdmr_runner.land): ECOSTRESS land surface temperature over the land within `band_m` of the river and within `airport_m` of the airport, at each pass that saw both (within 10 minutes), over the last `days`. Per `reach` and `zone` (airport), `day` and `night` apart (local solar hour 8 to 17, 20 to 5): `passes`, `band_mean`, `airport_mean` and `contrast` (band less airport, degC). The place means themselves are kept in the store under source `ecostress` (sites `band:<reach>:<zone>` and `airport:<zone>`, parameter `land_surface_temperature`). With region.toml's `[soil_moisture]`, `soil_moisture` gives how wet the land is where rain runs off into the water unmeasured (fdmr_runner.soil; NASA SMAP Level 4, 9 km, three-hourly, about two days behind): per area (`site`: `river:<reach>`, the land within `corridor_m` of each river below its dam, or `area:<name>`, a box), the latest period's middle `t` and its means over the area's land cells: `rootzone` and `surface` (water by volume, m3/m3), `wetness` (0 to 1, of what the soil holds), `percentile` (the root zone against that place's own climate for the time of year) and `rootzone_change_7d`. Every period is kept in the store under source `smap`. Each area also gives the water reaching it: `rain_24h_mm` and `rain_7d_mm` to `rain_day_end` (the Weather Service's daily precipitation analysis, 24 hours to 12:00 UTC; `rain_7d_days` days found) and `rain_7d_percent_normal` (against PRISM's normal for those days), and `snowmelt_7d_mm` and `snow_water_mm` to `snow_day_end` (SNODAS, modelled; no melt where there is no snowpack). Kept daily under sources `nws-precip` and `snodas`. For an area named in `[soil_moisture] openet`, `et_7d_mm` averages seven-day OpenET totals across every regular-grid sample box (`et_samples`, source `openet`, sites `<area>/sN`). The latest complete shared week ends at `et_day_end` (exclusive, midnight UTC). Omit these fields when no week qualifies within the 45-day age limit. The cycle index records metered requests separately in `fetch_status.openet`, including the last batch, next scheduled attempt, per-site query cutoff and last result. No update does not imply zero water loss. `tide_residual` gives, per NOAA tide station measuring water level, its measured level less NOAA's astronomical prediction (both above the station's MLLW datum) as hourly means over the last 7 days: `latest_hour` and `latest_m`, `mean_m`, `highest_m` (with `highest_at`), `lowest_m` and `hours`, m. The residual is everything that is not the tide: storm surge, wind set-up, low pressure, river flow at the Delta end, and the ocean's own slow rise and fall (El Nino, coastal waves); MLLW is the 1983-2001 epoch, so sea level's rise since is in it too. With 30 days of record it adds `mean_30d_m` (the slow part: the ocean's state, the river's set-up and the datum's age), `hours_30d` and `latest_less_30d_m` (the weather's part now). `ocean_state` (overlays.toml `[ocean_state]`) gives `enso`: the latest weekly sea-surface temperature anomaly in each Nino region (`weekly`, with `change_4w_c`), the latest Oceanic Nino Index (`oni`, at its season's middle month) and CPC's threshold, all from NOAA's Climate Prediction Center; and `sea_level`: satellite altimetry's sea level anomaly averaged over a box offshore (`day`, `anomaly_m`, `mean_30d_m`). Altimetry's reference period is its own (not the tide gauges' MLLW epoch), so the two agree in kind, not exactly. Station readings now include `wind_speed`, `wind_direction` (degrees true, from), `wind_gust`, `air_pressure` (hPa) and `water_level` (m above MLLW) where a station measures them. `level_checks` sets each station that measures its level (CDEC `gage_height`) against the reach that publishes `level` nearest it (within 1 km), over the last 7 days, with each series' own mean taken away, since a gauge and a model rarely share a datum: `steps`, `rms_m`, `range_ratio` (the model's tidal range, 5th to 95th percentile, against the station's), `lag_min` (how late the model's tide runs) and `mean_offset_m` (meaningful only on a shared datum).

When present, `fetch_status.openet` describes the last scheduled poll. Its `attempted` and `next_attempt` are Unix seconds. Each sample gives the last requested date in `through`. Its `latest_day` is the latest completed date in the local collection window, including on a failed request. Both are UTC day starts. A missing date does not prove the provider has no data. The sample dates can differ from the complete shared week in the soil overlay. Subtract one day from its exclusive end to identify the final included date.

Each reach's entry may carry `assumptions` (issue #22): how each of its inputs was carried past its last reading in this cycle, each with `input`, `how` and, where known, `last_reading` (UTC seconds) and `daily_held_flat` (a daily figure held through its day). A release made by a rule (fdmr_runner.releases) adds, for the flood-control rule, `reservoir`, `flood_space_m3` now, `least_flood_space_m3` over the forecast, `inflow_forecast`, `top_of_conservation_from` and, if storage reaches the top, `reaches_top_at`; for an upstream release forecast, `largest_rise_m3s`. The index's `fetch_status` is the last fetch's own account: `attempts`, `failures` and each `failed` source with its error.

The index's `model_version` fingerprints what the cycle ran with (issue #9): `code` (every module of the Python packages and the compiled engine), `region` (the region's package) and `calibration`, each the first 12 hex digits of a SHA-256. Beside it, `release` names the release that made the cycle, such as `"1.1.0"` (issue #171): the installed `fdmr` package's version, which python/pyproject.toml, Cargo.toml and ui/package.json all carry; the viewer, the validation page and the model editor show it, linked to its release on GitHub (tag `v<release>`). Where the region publishes more than one model version, `version` names the one the folder holds and `versions` lists them all (Model versions, below). A hindcast's index adds `hindcast`: `as_of` and how its forecasts were taken (held: past forecast issues are not kept).

The cycle's `charts.json` (index `charts`, where the region has `charts.toml`; tools/enc.py, issue #108) is the region's own file, built off-cycle from NOAA's electronic navigational charts and copied as it is. `cells`: each chart cell read (`name`, `title`, `scale`, `status`, `edition`, `update`, `edition_date`, `issued`, from NOAA's ENC catalogue, and `file_scale`, the cell's own compilation scale). `layers`: GeoJSON feature collections by the region's layer ids (for the Bay-Delta: `lanes`, `anchorages`, `channel`, `wrecks`, `sanctuary`). Each feature has `class` (its S-57 object class, or `boundary` for a file the region adds), `cell` (the chart it is from) and the chart's attributes for it (such as `OBJNAM`, `INFORM`, `VALSOU`, m below `sounding_datum`), coded values with their words beside them (`CATWRK` and `CATWRK_text`). Where cells overlap, the larger scale's features are kept. `credits` and `notes` say whose they are; the charts are not for navigation.

The seabed (issue #107) is not in a cycle: tools/seabed.py builds it off-cycle into three files served beside the basemap, `basemap/<region>.seabed.pmtiles` (Terrarium PNG elevation tiles, m on the stated datum; exactly 0 where the basemap has no water or no survey covers it; each zone to its own deepest zoom), `basemap/<region>.isobaths.pmtiles` (vector tiles, layer `isobaths`, lines with `depth`, m positive down) and `basemap/<region>.seabed.json` (`datum`, `datum_note`, `built`, `water`, `sources`: each with `id`, `title`, `credit`, `ref`, `resolution_m`, `datum` and `outline`, where it is the one drawn, finer sources first; `readout`: the chart datum's offset for the depth readout; and `model_bed`, a GeoJSON feature collection of the mesh's triangles whose bed differs from the survey's by more than `margin_m`, each with `model`, `survey` and `diff`, m).

The index also gives `timezone`, the region's own clock for the page's dates (issue #67); `reach_age_s`, how old each reach published on its own schedule is; `cycle_steps`, the cycle's steps before publishing, as the runner recorded them; and `problems`, each step that failed or was left out (`step`, `error`), with `status` then `degraded` (issue #55). A trial run adds `trial` (`name`, `maths`). Each reach's entry carries `maths`, the maths register's record of what it ran (fdmr_plugins.registry). The cycle's other files are named in the index where it has them: `overlays`, `fishing`, `blooms`, `flood`, `charts` and `skill`. `seabed` is `true` where the region has `seabed.toml`: its seabed is built off-cycle beside the basemap (`basemap/<region>.seabed.json`, `.seabed.pmtiles` and `.isobaths.pmtiles`; tools/seabed.py, issue #107), and the viewer asks for those files only then (issue #165). `shadow.json` is not named there; a reader asks for it.

Each night's log, `nightly/<date>.json` beside the cycles (with `nightly/index.json`, whose `logs` lists the dates, newest first), gives `date`, `generated`, `model_version`, `hindcast` (`as_of`, `cycle`, `kept`, `reaches`, what was `not_hindcast`), each `steps` of the night (`step`, `ok`, `seconds`, the last lines of its output) and `score`, the ledger's scores as in `skill.json`.

Each night also writes `validation/forecasts.json` beside the cycles (fdmr_runner.ledger.forecast_days, issues #103 and #131): how each day's forecast of each later day did over the last 30 days, per check point. It gives `generated`, `window_days`, `region`, `days` ("UTC"), `error` ("modelled less observed"), `points` (each `reach`, `source`, `site`, `parameter`, `name`), `columns` and `rows`. There is one row per point, kind of cycle (`live`, `hindcast`, or `live:<id>`, another model version's live cycles), `issue_day` (the UTC day of the cycle that made the forecast) and `target_day` (the day forecast), with `lead_days` between them. Each row has the standard measures of the prediction against the readings (`n`, `bias`, `rmse`, `crmse`, `correlation`, `nse`, `willmott`; fdmr_plugins.measures), persistence's on the same pairs (`persistence_n`, `persistence_rmse`, `skill_vs_persistence`), and the source model's where the reach publishes one (`source_n`, `source_bias`, `source_rmse`, `skill_vs_source`). A missing value is null. `versions` names the model that made each issue day's forecasts: per UTC day and kind, each distinct `model_version` of the cycles kept that day (from their own index.json), with `version`, the model version it was, where the region names its versions.

`validation/emulator.json` (fdmr_runner.emulator `evaluate --publish`, issue #193; written when the emulator is trained, not nightly) scores the what-ifs' emulator against the full model. Each hold-out group of the model's runs (a year, or a group the training run names) is left out in turn, the emulator fitted on the rest and run on it. It gives `generated`, `groups`, `held_out` (per group: `runs`, `trained_on`, and `stations`, each CDEC site's `n`, `rmse`, `bias`, `nse`, `r` in uS/cm, emulator less model), `stations` and `x2` pooled over the groups and split into `typical` days and `extremes` (days with an input beyond the training's 5-95% range; for X2 `n`, `placed_by_one_only`, `rmse_km`, `bias_km`, `largest_km`), `envelope` (per input: `min`, `max`, `p05`, `p95`; `q_net` the net flow in, `q_net_30` its 30-day mean, `q_<group>` a flow group, `ec_sea` and `ec_<river>` the waters' EC, `tide_range`, `tide_mean`), `training` (each run's `name`, `group`, `first_day`, `days`), `stations_named`, `x2_threshold` and `seconds`. The first `spinup_days` of each run are not scored.

Beside it, each night writes `validation/series.json` (fdmr_runner.ledger.station_series, issue #146): each scored check point hour by hour over the same 30 days, for the validation page's drill-down. Only points with a prediction scored in the window are in it. It gives:
- `format` ("fdmr-station-series"), `version` ([0, 1]), `generated`, `window_days`, `region` and `days` ("UTC");
- the hourly axis: `start` (UTC seconds, on the hour), `step` (3600) and `hours`;
- `leads_h`: the hours ahead the ledger keeps, hourly to 48 and six-hourly to 360;
- `points`, each with `reach`, `source`, `site`, `parameter` and `name` (as in `forecasts.json`), and:
  - `q`: the step its values are kept to, in the parameter's stored units. It is the largest 1, 2 or 5 times a power of ten that is at most 1/200 of the spread of the point's values;
  - `measured`: one value per hour of the axis, the reading nearest that hour within 30 minutes;
  - `forecasts`: one per kind of cycle (`live`, `hindcast`, `live:<id>`) and issue day, from the first cycle kept that UTC day. Each gives `kind`, `issue_day`, `cycle` (UTC seconds), `persistence` (the last reading at the cycle's time, within 6 hours, held), `values` (one per `leads_h`, at `cycle` plus that many hours, up to the last hour that has come) and, where the reach publishes its source model, `source_less_forecast` (the source model's value less ours, at the same hours).

Every value is a whole number of `q`, and null where there is none. Each list (`measured`, `values`, `source_less_forecast`) is given as changes: each number is that value less the last value given before it in the list (the first less 0), and nulls are skipped. A reader adds them up and multiplies by `q`. `persistence` is given whole.

The cycle's `skill.json` (index `skill`) scores the prediction ledger (fdmr_runner.ledger, issue #9). Four times a day a cycle's predictions are kept at every check point (each map station a model covers, for the quality it measures; each river gauge below a release, flow; each network flow check that names its channel, flow), hourly to 48 hours ahead and six-hourly to 15 days, with the cycle's own index.json (without its large arrays) as the record of how it was made. Each kept prediction whose time has come is set against the reading nearest its time, within 30 minutes. `skill.json` gives, over the last `window_days` (30), the `cycles` kept (and `cycles_by_kind`: `live`; `hindcast`, a run made afterwards as of a past time; and `live:<id>`, another model version's, kept for its own reaches only), and `groups`: per `kind`, `reach`, `parameter` and `lead` band (0-6 h, 6-24 h, 1-2 days, 2-5 days, 5-15 days) the `pairs`, `mean_misfit` and `rms_misfit`, measured less predicted, in the parameter's stored units (m3/s, degC, uS/cm, psu), with `rms_persistence` (the benchmark that nothing changes: the last reading at the cycle's time, held) and `skill_vs_persistence` (1 - RMS / persistence's RMS; above 0 beats it); and `points`, the same per check point (`reach`, `source`, `site`, `parameter`, `name`, `leads`, keyed by kind and band). `kept_this_cycle` is how many values this cycle added to the ledger (0 between the four a day).

The cycle's `shadow.json` (beside index.json, published with a network reach whose region's `dsm2.toml` has `[shadow] days`; `fdmr_runner.shadow`, issue #120) is our own solver run beside DSM2's HYDRO. The Bay–Delta viewer selects the Sturgeon version. The reference run remains available for comparisons. Over the DSM2 run's last `days` days, from HYDRO's state at the window's start and with DWR's gates operated by DWR's own rules, the solver includes the region's carried rivers and flooded ground. Our EC transport warms on HYDRO before the window and transfers common-channel and pool salt mass by identity onto the expanded solver grid; it then advances on our solver's own water without a tidefile or QUAL run. It gives `reach`, `run` (the DSM2 run's folder), `days`, `ok` (whether it ran) and, if not, `error`; `window` (`start`, `end`, UTC, `days`, `step_s`); `seconds` (`rules_to_window`: DWR's rules run up to the window on HYDRO's water, `solver`, `transport`, `compare`, `total`); `peak_mb` (the most memory the shadow's own process held, MB); `network` (`nodes`, `channels`, `pools`, `flooded`, `gates`, `rules`); `initialization`, the added river and ground assumptions; `transport`, the warm-up, transfer and solver mass budgets (the transfer separates common mass from added river and initially wet ground mass); `overall`, every common channel end over the window (`channel_ends`): `level_rms_m`, the RMS difference of the level (m), and `flow_rms_over_tidal_spread`, the RMS difference of the flow over HYDRO's tidal spread there (its standard deviation, at least 1 m³/s), each with its `median`, `p90`, `max` and `max_channel` (DWR's number of the channel with the largest); and `checks`, one per check the cycle makes (dsm2.toml's flow, net-flow and EC checks): `kind` (`flow`, `net`, `ec`), `name`, `at` (a channel, or DWR's output name), `unit` (m3/s, uS/cm), `values` compared, `hydro_mean`, `ours_mean`, `mean_difference` and `rms_difference` (ours less HYDRO's), and for a flow `hydro_net`, `ours_net` and `net_difference`, the means of each after Godin's tidal filter (ref:godin1972) where its full window fits; or `error`, if that check could not be made. Channel flows compare step means; named flow outputs compare instantaneous computational-point interpolation. EC compares our transport's station values with QUAL at matching UTC quarters. With dsm2.toml's `[shadow] version` (and the runner's `--versions` folder), our water and EC are also published as that model version's reach (below), over only the overlap with the reference publication. Its channels, nodes, original pools, flooded-cell pools and face links share the field writer's ordering; `pool_water` points locate the cells. It publishes EC, salinity and the mean of the two solver end elevations in metres on the exact same UTC quarters. Depth remains unavailable. With `shadow.transport_quality` enabled, the operated solver can also publish experimental `temperature` (°C) and suspended sediment `ssc` (mg/L). Both use the same EC sample indices. Nodes contain pool values after the junction columns. Each layer must pass its own input and balance checks. Read `quality_fields` for availability and `transport_checks.operated_quality` for the issue, forcing digest, initial inventory, exchanges, residuals or reasons for absence. A concentration alone supplies no burial or pollutant exchange rates. The internal `operated-quality.json` records time-aligned inflows and weather, with no reference solver outputs. `version` names it, `published` is the folder it went to and `seconds.publish` how long that took; `publish_error` says why it could not be published, and the comparison stands without it.

## Model versions (#172)

A region may publish more than one model version of each cycle side by side, so that a newer model can be seen and scored beside the one in use before it replaces it. Its `region.toml` declares them:

```toml
[versions]
default = "dsm2"

[versions.dsm2]
name = "DSM2"
about = "..."

[versions.ours]
name = "Sturgeon"
about = "..."
```

`default` is the version at the cycle's own paths, the one a reader gets without asking. Each table is a version, keyed by its id (lower-case letters, digits and hyphens), with `name` and `about` (a sentence or two, for the viewer), in the order the viewer lists them. A region without `[versions]` publishes one version, and its cycles are as above.

**Public Delta policy.** The map, editor and gauge review open `current/versions/ours` directly. The root remains the DSM2 reference for the matched forecast archive. Its ledger kind is `live` and Sturgeon keeps `live:ours`. A missing solver run cannot fall back to the reference. Previously generated DSM2 what-ifs cannot supply the public Delta map. Preserve the historical kind identities when scoring.

**Where each version is.** The default is the cycle itself: every path above is unchanged, and a reader that knows nothing of versions reads it as before. Each other version is a folder of the cycle, `versions/<id>/`, laid out as a whole cycle: its own `index.json`, `geometry/` and reach folders, and its own `overlays.json`, `fishing.json`, `blooms.json` and `flood.json`, made again from its own water. A reader opens it as it opens a cycle. The reaches a version publishes itself come from its own model; every other file in its folder is the default's, the same file (a hard link), so a version costs only its own reaches on disk. A version is published with the cycle and replaced with it, so a reader never mixes two cycles.

**The index.** Each folder's `index.json` names the version it holds, `"version": "ours"`, and lists them all, the same in every folder:

```json
"versions": {
  "default": "dsm2",
  "list": [
    { "id": "dsm2", "name": "DSM2", "about": "...", "path": "", "release": "1.2.0",
      "model_version": { "code": "...", "region": "...", "calibration": "..." },
      "own": ["delta"], "layers": { "delta": ["flow_up", "flow_down", "area", "level", "ec", "salinity", "temperature", "ssc"] } },
    { "id": "ours", "name": "Our solver (trial)", "about": "...", "path": "versions/ours/", "release": "1.2.0",
      "model_version": { "...": "..." }, "own": ["delta"], "layers": { "delta": ["flow_up", "flow_down", "area", "level", "ec", "salinity"] } }
  ]
}
```

- `path` is the version's folder relative to the cycle's: `""` for the default.
- `release` and `model_version` are the release and fingerprints of the code that made it, as at the top of the index.
- `own` lists the reaches the version publishes from its own model. For the default, it is the reaches another version publishes in their place: where the versions differ. Every reach not in a version's `own` is the default's.
- `layers` gives, for each of those reaches, what it publishes: its `fields` and `quality_fields`, less its `bed_fields`. A version without a field the default has (for example, a run missing measured sediment inputs) does not list it, and its reach entry does not offer it.

Each reach a version publishes itself has its own entry in its index, as a linked reach's (its `flow_source`, `assumptions`, `maths`). The runner hands it to the publish as a folder like a linked reach's (`fdmr_runner.publish --version <id>=<folder>`), and checks that it was made from the same run as the default's reach of that id (the same `now`). A version whose reach is missing or from another run is left out of the cycle and is one of the cycle's `problems`; the default is published whatever happens to another version. A hindcast, a trial and a what-if are the default version only: their index names it in `version` and has no `versions`.

**Current-only dependencies.** The optional `--version-currents` switch applies a changed network's forecast discharge to its estuary and coastal meshes. Both editions list these reaches in `own`, with `layers` limited to `["u", "v"]` for that comparison. The alternate reach's `exchange_increment` identifies the donor network, supported UTC times, method and decoded discharge residuals. The change is depth-uniform and also applies to any published surface and near-bed views during that interval. Water levels, salt, heat and sediment fields still come from the shared run. There is no new scalar prediction series. The original station and hourly archive scope is unchanged. With this option an invalid handoff stops the new publication before it replaces the previous issue.

**The prediction ledger.** The default's predictions are kept as before, as kind `live`. Another version's are kept as their own kind, `live:<id>`, at the check points on its own reaches only: elsewhere its water is the default's. The ledger's record of how each cycle was made carries its `version`. So `skill.json`, `validation/forecasts.json` and `validation/series.json` score each version apart, by kind.

**For the Bay-Delta**, Sturgeon supplies the public Delta stage, flow, conductivity and salinity. Its transport warms up on HYDRO water and restarts on its own expanded network. The root reference run is retained for the benchmark, initial conditions, canal withdrawals and Bay boundary. Historical forecasts keep the station assignments in effect at issue time. The 5% target for comparison remains an accuracy goal.

A station in `overlays.toml` may specify `model_channel = { reach = "delta", id = 512 }` when a documented station lies beside the wrong side of a gate. Use the reach and stable channel id for tide checks, water quality and new forecast points. Keep the physical coordinates, distance filter and reach ownership rules. Missing channel support means no match. Stations without this setting keep nearest-line placement.

## Reach geometry (`geometry/<reach>.json`)

Where each element lies, for the compute engine and for drawing. For a 1D reach:

```json
{
  "reach": "river",
  "dims": 1,
  "elements": [{ "start_m": 0.0, "end_m": 1002.3 }, "..."],
  "lines": [[[-122.4462, 40.6078], ["..."]], "..."]
}
```

A river reach whose temperature is modelled also has `<day>.quality.fdf` per day, with `temperature` (degC) per element, and its index entry lists `quality_fields` and carries `temperature_checks`: for each station measuring it, its chainage (`km`), `readings`, the model's misfit before correction (`mean_misfit`, `rms_misfit`, degC, measured less modelled) and its miss when the correction is made from the other stations alone (`left_out_mean`, `left_out_rms`).

A reach whose quality fields are corrected toward stations also publishes the source it corrects, so that the correction can be judged against it (issue #103). Its index entry's `source_fields` maps each corrected field to the field holding its value before the correction, in the same `<day>.quality.fdf`: a river's `temperature` to `temperature_source` (its temperature carried down before the stations correct it), and a mesh reach's `temperature` and `salinity` to `temperature_source` and `salinity_source` (NOAA's forecast as NOAA gives it). These are not listed in `quality_fields`: the map does not show them. The prediction ledger keeps each source value beside the prediction and scores both (fdmr_runner.ledger).

`start_m` and `end_m` are distances along the reach (chainage). `width_m` (optional) is the element's water-surface width at its median flow over the published steps: a reader spreads flow particles across it, and seeds them evenly over the water's surface, as for a network. `fickian_m` (optional) is how far below a release in that element Fischer's longitudinal dispersion holds, m, at its median flow: U times six of Fischer's Lagrangian time scales T = 0.30 l^2/(r u*), with l the half width and r the mean depth (Fischer 1966, eq. 57; Taylor's theory holds only past t/T = 6). Nearer a release than that, the real cloud is more drawn out and lopsided than a dispersion coefficient gives. `lines` holds a short polyline per element, longitude and latitude, from its upstream end to its downstream end.

`form` (optional; river reaches, issue #27): each element's shape from its line, sampled every 100 m, as lists in element order: `turn_deg`, the net change of heading over the element, degrees, positive to the left; `abs_turn_deg`, the sum of its absolute changes of heading (its bending, however it alternates); and `sinuosity`, its length along the line over the straight distance between its ends. For matching maths modifiers for a kind of place to every place of that kind.

### Network geometry (1D, version 1.1)

A channel element can carry `ambient_width_m`, a positive width in metres for placing ambient markers across the channel. The [viewer](../ui/src/ui/map.ts) uses half this span on either side of the centreline when present, falling back to the normal channel half-width otherwise. The override leaves the hydraulic area, tracer positions and marker volume class unchanged.

A channel network, such as a tidal delta, is many short channels meeting at junctions. Each element is one channel:

```json
{
  "reach": "delta",
  "dims": 1,
  "network": true,
  "elements": [{ "id": 1, "up": 1, "down": 2, "start_m": 0.0, "end_m": 5762.1 }, "..."],
  "nodes": [{ "id": 1, "lon": -121.3141, "lat": 37.6712 }, "..."],
  "lines": [[[-121.3141, 37.6712], ["..."]], "..."]
}
```

- `id` is the flow source's own channel number.
- `up` and `down` are junction ids. Flow is positive from `up` to `down`.
- `start_m` is 0 and `end_m` is the channel's length.
- `width_m` (optional) is the channel's mean water-surface width: for DSM2, each of its cross-sections' width at the channel's mean wetted area over the run's last week, averaged along it. A reader spreads the channel's flow particles across it, and seeds them evenly over the water's surface, as on a mesh, so that particles are as dense on both sides of a join.
- `manning`, `dispersion_m` and `bottom_m` (optional, issue #177) are the channel's own values in the flow source, for the model editor to show: Manning's n; the dispersion length, m (DWR's per-channel lambda, a dispersion coefficient K = lambda |u|); and the bed's elevation at the upstream and downstream ends, m, on the level's datum. A network whose every channel shares one value publishes none, and its block's descriptor gives it.
- `bank` (optional, issue #139) is the channel's bank type, an id of `substances/banks.toml`, from the region's shoreline survey (`regions/<id>/bank_channels.json`, tools/bank_channels.py). A floating parcel in the channel meets its banks by lateral mixing and strands there with its substance's share for that type; the channel's shear velocity then takes its own `manning` for the bed and the bank type's n for its two banks, each over the wetted perimeter it takes (docs/maths.md, lateral-mixing-to-typed-banks). A channel with no `bank` is untyped: nothing strands there. The reach's entry in `index.json` then carries `banks`, how many channels are typed.
- `nodes` gives each junction's position. A junction may carry a `kind`:
  - `stage_boundary` is where the sea sets the level; water leaving there goes to sea;
  - `flow_boundary` is where a river or boundary flow enters or leaves.
- `lines` runs from the `up` junction to the `down` one.

A network may also have pools: well-mixed bodies of water, such as flooded islands and forebays, joined to junctions.

```json
"pools": [{ "id": "clifton_court", "area_m2": 8534000, "bottom_m": -2.36, "nodes": [72] }],
"links": [{ "pool": "clifton_court", "node": 72 }],
"exports": [{ "name": "swp", "label": "State Water Project pumps (Banks)", "pool": "clifton_court" }]
```

- A pool may carry `lon` and `lat`, where it lies, for drawing; without them a reader places it among the junctions it joins.
- A pool may carry `points` spread over mapped water for drawing particles. The optional `polygons` field uses GeoJSON MultiPolygon coordinates in longitude and latitude. Each polygon starts with a closed exterior ring followed by its closed islands. Separate polygons represent separate water surfaces. These fixed shores do not set storage or the current extent of flooding.
- Older `outline` lists may contain unjoined paths. Draw a legacy fill only for a single closed ring. Keep particle points and the editor marker available when the boundary is ambiguous.
- `links` lists every pool's connections to junctions. Their order is the order of the link field file below.
- `exports` names the external flows that are exports: water pumped out of the network. Each sits at a `node` or in a `pool`.
- `gates` (optional, issue #177) lists the network's gates, for the model editor to show: each with its `name`, the junction it stands at (`node`), and the `channel` end or `pool` it closes, where it closes one. A network with `gates` and none listed has no gates.

The solver transport writer keeps channel cross-sectional area, external inflow, export and withdrawal at 32-bit floating-point precision alongside channel and opening flows. A single integer scale for a whole day can erase small tributaries or change speeds when the same tide is split across files. Older files still decode using their own declared field encodings. See the [day boundary comparison](../tools/validation/delta_tidal_routes_20261230/README.md).

Each day of a network reach then has two more field files beside `<day>.fdf`:

- **`<day>.nodes.fdf`** has one element per junction, in `nodes` order, then one per pool, in `pools` order. Its fields:
  - `inflow` (m3/s): water coming in from outside;
  - `export` (m3/s): water taken by the named exports;
  - `withdrawal` (m3/s): water taken by anything else, such as farm intakes;
  - `volume` (m3): each pool's water, with no value at plain junctions.
- **`<day>.links.fdf`** has one element per link. Its `flow` field (m3/s) is positive from the pool to its junction.
- **`<day>.quality.fdf`** has one element per channel, like `<day>.fdf`, and holds water-quality fields: `ec` (uS/cm), `salinity` (psu), `temperature` (degC), `ssc` (suspended sediment, mg/L, the mean of the channel's two ends, from the sediment run), `bed_mud` (kg/m2) and `erosion` (kg/m2/s), the sediment settled on each channel's bed and the rate it is scoured back up, for pollutants that ride on the sediment (the reach's entry then carries `sediment`: `settling_velocity_m_s`) `depth` (m, the water's depth over the channel's bed, the mean of its two ends: DSM2's own depth over DWR's cross-sections), and `ri_e` (#181): Fischer's estuarine Richardson number for the channel over a lunar day centred on the step (fdmr_plugins.stratification; nought where its water is fresh), written up to 10, a larger number as 10; the map's "Mixing" layer. The reach's index entry lists them as `quality_fields`; those that describe the place rather than the water (`bed_mud`, `erosion`, `depth`) are also listed as `bed_fields`, and are not carried on with the water into a reach downstream (the export canals carry only the water's own fields, each in the unit of the network's file). They live in their own file so that moving parcels does not mean downloading them; a reader loads it only to show them. A `.nodes.fdf` may also carry each pool's `ec`.

### Mesh geometry (2D, version 1.1)

A 2D reach is a triangular mesh, such as the Bay's (from NOAA's forecast, coarsened). Its geometry file:

```json
{
  "reach": "bay", "dims": 2,
  "lon": [-122.48, ...], "lat": [37.81, ...],
  "x": [1960123.4, ...], "y": [631234.5, ...],
  "depth_m": [12.3, ...],
  "triangles": [[0, 1, 2], ...],
  "edges": { "open": [[4, 9], ...], "delta": [[5310, 5311], ...] }
}
```

- `lon`, `lat`: each node, for drawing. `x`, `y` (m): the same nodes in a planar projection (the source model's own), for moving parcels.
- `depth_m`: still-water depth at each node, positive down, on the datum of the `level` field.
- `diffusivity_m2s` (optional): each node's horizontal diffusivity, m²/s, for a reader's random walk: Okubo's eddies at the node's own patch size plus Elder's shear at its depth and tide-averaged current (`fdmr_plugins.fvcom.mesh.diffusivity`). A reader without it uses one value everywhere.
- `triangles`: node triples, counter-clockwise in `x`, `y`.
- `edges`: boundary edges that are not land, as node pairs: `open` where water leaves to the open sea, and one list per handoff, named by the reach it hands to. Every other boundary edge is land.

Each day's `<day>.fdf` has one element per node, `u` and `v` (m/s, depth-averaged, east and north) and `level` (m), all linear within each triangle. A mesh's geometry may also carry `mouth` (issue #114): its `name` and `inside`, a string of one character per triangle, `1` for the triangles on the estuary's side of a line across the mouth (the region's `exchange.toml` [mouth]), `0` for the rest; a reader counts what is in the water inside and what has come in. And `shores` (issue #114): `edges`, land edges as node pairs, and `types`, each one's bank type (an id of `substances/banks.toml`), from the region's shoreline classes (NOAA's ESI, `banks.toml` [esi]); a floating parcel meeting one strands with its substance's share for that type. Land edges not listed are untyped: nothing strands there. And `storage` (issue #134): tidal marsh and flats beside the mesh that its triangles leave out, each unit `name` (its OpenStreetMap area and number), `node` (its mouth: the mesh node it fills and drains through), `reach_m` (the mesh's water about the mouth it draws from), `area_km2`, `prism_m3` (between mean lower low and mean higher high water) and its table, `levels` (m, on the mesh's own datum at its mouth) and `volumes` (m³ held at each). A reader holds a unit's water at the mesh's level at its mouth; a parcel within `reach_m` of it goes in at the rate the water does over a rising tide and comes back out at the mouth as it falls (`fdmr_math::tidal_storage`). The `mouth` may also carry `bays` (issue #197): `names`, the estuary's bays (exchange.toml [[bays]]), and `of`, one character per triangle, the number of its bay (`1` for the first) or `0` for none; a reader keeps the time each release spends in each (the residence and exposure times of `exchange.json`'s `timescales`). `<day>.quality.fdf` holds `temperature` (degC) and `salinity` (psu), depth-averaged, and `depth` (m): the water's depth, `depth_m` plus `level` (FVCOM's total depth; none below 0), listed in `bed_fields` as the Delta's is. `<day>.layers.fdf` (version 1.2, where the entry has `layered`) holds temperature and salinity in layers. The Bay's layers are the top, middle and bottom thirds of the depth, from NOAA's 20 even sigma layers; why that scheme is in `regions/sf-bay-delta/bay.toml` [layers], and how it compares with USGS's cruise profiles in `tools/validation/bay_layers`. A 2D reach's steps may differ from the other reaches' (the Bay's are hourly, as NOAA publishes them), and it may end sooner: its entry in `index.json` carries its own `time`.

#### Compatible transport correction (experimental, field-file major 2)

A corrected mesh day may additionally carry `transport_psi_hi`,
`transport_psi_lo`, `transport_bubble_hi` and `transport_bubble_lo`, each a
node-aligned, finite, unquantized F32 field in `m3/s`. All four are required on
every day of that reach. Each hi/lo pair decodes as `float64(hi)+float64(lo)`.
For fraction `a` of the interval beginning at a knot, the streamfunction is
`psi=(1-a)*psi_left+a*psi_right+4*a*(1-a)*bubble_left`. The bubble belongs to
the left knot, including intervals across adjacent day files. Missing
intervals, overlapping knots and changing timestep lengths are refused.

The actual particle velocity is the barycentric base `u,v` plus
`(dpsi/dy,-dpsi/dx)/H`, where `H` is the same barycentric depth used by the
particle engine. The rotated gradient is constant in each triangle and has
continuous normal transport across internal edges. It must not be projected
back to nodal velocities. The same correction applies to each current view;
backward tracking reverses it with the base velocity. The Godin net-flow
display filters base velocity, depth and transport coefficients separately;
it is not the exact temporal mean of the full ratio `delta_q/H`. Physical dye
parcels always use the instantaneous corrected field.

This prototype requires fully wet finite carrier fields (`H >= 0.1 m` at
every node); it does not define wetting/drying of the correction. A publisher
must compute it from the exact serialized geometry and carrier values, audit
cell, shoreline and interface fluxes, and keep an unchanged control. Zero
added divergence preserves existing continuity residuals; it does not repair
the source model's complete water budget. Edge-integrated matching also does
not imply matching the full spatial normal-flow trace.

These fields change the meaning of the carrier, so their file header **must
use major version 2**. Older readers reject it instead of silently ignoring
the correction. New readers accept legacy major 1 and corrected major 2,
reject incomplete or duplicate required fields, and reject transport fields
disguised as major 1. Files without the correction retain their original
major-1 bytes. This representation is experimental; its availability in the
reader is not a declaration that a coastal correction is promoted.

### Handoffs between reaches (version 1.1)

`index.json` may list where parcels leaving one reach enter the next:

```json
"handoffs": [{ "from": "river", "to": "delta", "node": 330 }]
```

Here, parcels passing the end of the `river` reach enter the `delta` network at junction 330, in the channel that starts there, at the moment they arrived, with their mass.

Such a handoff may add `hidden`: the network's channels, by their place in its geometry's `elements`, whose water the river handing over already draws (region.toml `drawn_by_from`, by channel id; #189). For the Sacramento these are DWR's channels 700 to 703, which run 12.6 km on up the river from node 330 to a dead end, within 0.37 km of the river's own line. The network still carries their flow and its parcels there; a reader draws no flow particles or banks in them and offers them for no release, so the same water is not drawn twice.

A river reach ends where it hands its water over, so no water is drawn twice and none is left undrawn (#187). One routed on past that place, to a gauge below it, is published only to the element holding it (region.toml `drawn_to`): the Sacramento is routed to Freeport, whose flow DSM2 takes in at its node 330 in Sacramento, 19 km of DWR's channels above the gauge, and is published to node 330. One that would stop short of the next reach is carried on to it (`mouth`, with `top` where a branch starts at the split above its first gauge).

A river reach may also end on another, as a tributary joins a river: `{ "from": "feather", "to": "river", "at_m": 354012.3 }`. Parcels passing its end enter the other reach `at_m` metres along it. A river that divides in two (a bifurcation) has two such handoffs, each with a `share`, the measured part (0 to 1) of its water entering that branch at the cycle's time, the two summing to 1: `{ "from": "bovenrijn", "to": "waal", "at_m": 0.0, "share": 0.66 }`. Each parcel passing its end is cut in two by mass, one part into each branch.

For changed releases, the [runner](../python/fdmr_runner/river_handoffs.py) follows both branches. It uses unrounded discharge fractions for signed flow changes and assigns the remainder to the second branch. The public `share` field retains four-decimal rounding. Missing or inconsistent branch data prevent routing that change. A join downstream of the last receiving gauge already takes the whole tributary flow, including its change, exactly once.

Where a network reach meets a mesh reach that covers some of its water (the Delta and the Bay), the join is a line, the mesh's edge, and runs both ways:

```json
{ "from": "delta", "to": "bay", "owned": [416, 417, ...],
  "cuts": [{ "element": 51, "at": 0.809, "inside": "down", "x": 2009876.5, "y": 541234.4, "lon": -121.8003, "lat": 38.0191 }, ...],
  "junctions": [] }
```

- `owned`: the network's channels lying in the mesh's water from end to end. The network still publishes their flow; nothing is tracked in them, and a reader does not draw them.
- `cuts`: every channel with one end in the mesh's water, cut where it enters (`at`, 0 to 1 along the channel from its upstream end; `inside`, which end is the mesh's). The network draws and tracks only its own part. A parcel or flow particle carried past the cut toward the mesh passes to the mesh at `x`, `y` (the cut's place in the mesh's coordinates, just inside it). One crossing the mesh's handoff edges (named after the network, in its geometry's `edges`) comes back at the nearest cut, into that channel's own part, moving out. Cuts are numbered in the order listed, across all of a network's joins.
- `junctions`: any junction inside the mesh where one of the network's own channels, wholly outside, meets an owned one: it serves as that channel's cut, at its end (`element`, entered at its upstream end for `fraction` 0, downstream for 1). Here `node` is the junction's index in the network geometry's `nodes` list and `id` its id; everywhere else in the format (a handoff's `node`, `outlets`, `links`, `exports`, a pool's `nodes`, an element's `up` and `down`) a junction is named by its id.

The model runner makes the mesh's flow through its edges by each cut equal the network's flow in that channel at the cut, hour by hour, and the mesh's water quality meet the network's there (specification 7.4; published as the mesh reach's `outflow_correction` and `quality_seam`).

Where two mesh reaches meet along a line (the Bay and the coast, #113; `fdmr_plugins.meshjoin`), each mesh's geometry lists its edges on the line under the other's id, and the two lists are the same edges, node for node, in one plane (the coastal mesh's `x`, `y` are the Bay mesh's own coordinates). The join is listed for the record:

```json
{ "from": "bay", "to": "coast", "meshes": true, "edges": 65, "shared": 62 }
```

- `edges`: the inner mesh's edges on the line; `shared`: those the outer mesh has too, at the same places. At the line's ends, where each model draws its own coastline, an edge may have no partner: what crosses it enters the other mesh at the nearest place on it, within 5 km.

A parcel or flow particle crossing an edge on the line enters the other mesh at the same point. The model runner makes the outer mesh's flow across each part of the line the inner's, hour by hour, and its water quality meet the inner's along it (specification 7.4; published as the coastal reach's `join_correction`, `quality_seam` and `overlap`).

A coastal reach (kind `coastal-field`) is a mesh reach like the Bay's. Its `u`, `v`, `temperature` and `salinity` are those of the water carried, the top 100 m or the whole depth where shallower (regions/<id>/coast.toml `upper_m`), and its `depth_m` and `depth` that water's depth; its layers are thirds of that water. Its fields are its model's 3-hourly output filled to each hour (`fdmr_plugins.roms.fields`). The source model's own 3D fields are not published; the runner keeps them for runs in full 3D (#112, #149), fetched in a nightly run of their own (`fdmr_runner.coast --levels`): regions/<id>/coast.toml `[model_levels]`. The cycle's fetching from NOAA has a budget, regions/<id>/coast.toml `[budget]`.

Where a network's pumps feed canals (a reach of kind `canal-network`), the join lists `outlets` instead:

```json
{ "from": "delta", "to": "canals", "outlets": [{ "export": "swp", "node": 1 }, "..."] }
```

Each names one of the giving network's `exports` and the junction of the canals reach its water enters. What that export's pumps take, parcels and flow particles, is passed on there instead of leaving the model; the network's other exports still take things out. The canals reach is itself a network (its geometry also lists `inlets`, the same pairs). Each canal is a chain of channels, its flow at every moment the giving network's export, the same along it. Its `exports` are each canal's last junction, where the water is carried on beyond the map. Its `quality_fields` are the intake's, carried down at the water's travel time (`fdmr_runner.canals`; regions/<id>/canals.toml gives each canal's route, its end and its sourced cross-sections).

Each parcel belongs to one reach at a time, with its mass, so the reaches together conserve mass whatever their two flows do (specification 7.4).

## Model edits (a what-if specification, #131)

The model editor (`/sturgeon/<region>/editor/`) keeps a region's edits as a what-if specification. This schema is the contract between the editor and the runner's run-on-request side, which #130 builds. A visitor can do two things with it:
- **Save it** as a JSON file.
- **Propose it as a change:** download a patch to the region's data (below).

Only the owner can send it to the runner. The owner's key is entered once in the editor and kept in that browser's localStorage; it is never in the repository. The runner runs the what-if as its own file set beside the live forecast. The public puts no load on the runner.

```
{"format": "fdmr-model-edit", "version": [0, 1], "region": "sf-bay-delta", "title": "...", "created": "2026-11-29T19:36Z",
 "base": {"cycle": "2026-11-29T19:00Z", "model_version": {"code", "region", "calibration"}, "release": "1.1.0", "contract": "0.1"},
 "edits": [...], "run": "Not run: ..."}
```

**`base`** is the published model the edits start from: the cycle the editor drew, its `model_version` and `release` (where its index gives one), and the block contract's version.

**`edits`.** Each names:
- its `block` (the descriptor's id);
- its `descriptor` (the descriptor's file);
- its `change`;
- `departs`: true where the edit leaves its sources. A law chosen from the maths register keeps the register's source; a changed value or boundary departs.

**The kinds of change:** three the editor makes from a block's drawer, two it makes from a part's (#178), and three scenarios (#130, #159).
- **`change: "law"`:**
  - `process`;
  - `published`: the law the published model uses;
  - `to`: another law the maths register allows for the block's kind of water. These come from `ui/public/blocks.json` `register`, built from `python/fdmr_plugins/registry.py`; for `vertical`, a profile listed in docs/contract.md section 3.
- **`change: "value"`:**
  - `name`: the descriptor's value;
  - `file` and `at`: where the value is set, as the descriptor names it;
  - `sources`;
  - `published`: its value, or its summary where the descriptor gives only that;
  - `to`: the new value, which is a number, a string, or JSON for a table or a list.
- **`change: "port"`:**
  - `port`;
  - `quantity`;
  - `published`: where the port's quantity is supplied from. That is a `boundary:<kind>:<site>`, another block, or a source;
  - `to`.

- **`change: "part"`** (#178): part of a block given a value of its own, over the block's.
  - `parts`: `{"channels": [...]}`, channels of a network block by their ids (an open-data network's own, in its `<network>.toml`; DWR's channel numbers in the Delta), or `{"stretch": {"from_m", "to_m"}}`, a stretch of a river reach by its chainage, m from the reach's top;
  - `name`: `manning` (a network's channels: Manning's n, set, 0.005 to 0.2) or `dispersion_factor` (a network's channels or a river's stretch: the block's dispersion times this, 0.05 to 20);
  - `to`.

  Made in the copy's `parts.toml` (`regions/<region>/parts.toml`: `[[part]]` tables of `block`, `channels` or `stretch`, and each value as `{ value, unit, source }`; a later one sets over an earlier, factors multiply; fdmr_plugins.carve). An open-data network's solver takes each channel's Manning's n, and its transport block each channel's dispersion length times the factor. The Delta's run takes both in its own copy of DWR's CHANNEL table (`MANNING` set, `DISPERSION` times the factor), which HYDRO, our solver and QUAL read. A river's elements whose middles are in the stretch take its longitudinal dispersion coefficient times the factor, and, with the cross-channel shear, their lateral mixing over it, so that the shear's long-time spread is the factor times as large.
- **`change: "carve"`** (#178): part of a block carved out as a block of its own.
  - `id`: the new block's id (small letters, digits, `_` or `-`, from a letter);
  - `title` (optional): its name;
  - `parts`: as for `part`;
  - `values`: its own values, `{"manning": n, "dispersion_factor": f}`, either, both or none;
  - `laws` (optional): must be its parent's; a carve naming another is refused, with the reason (no solver of ours takes a law of its own for part of the water it solves yet).

  Made in the copy as a descriptor, `blocks/<id>.toml`, with `carved_from`, `[block.parts]`, the parent's laws, its own values and a port at each cut; the parent gains the matching port at each cut (docs/contract.md section 9, "Carving"). The copy is checked as `tools/check_contract.py` checks the repository's descriptors, and a carve it refuses is undone and reported. Both sides of a cut solve together (`shares`), so the carve runs on whichever solver runs its parent, with its values applied as a `part`'s are. Carves do not overlap.
- **`change: "dam-release"`** (no `block`):
  - `reach`: a river-routing reach with a release gauge (its dam's release, the reach's top);
  - `flow_m3s`: the release, m³/s, 0 to 20,000;
  - `from`, `to`: UTC times such as `"2026-12-01T12:00Z"`; `to` null or absent: to the end of the forecast.

  The release is set to that flow over that time, in place of what was measured or forecast, and the difference is carried down the reach at the wave's speed, unchanged in size, to every gauge below it (fdmr_runner.scenario). A reach that joins another river (the American, the Feather, the Yuba) carries the difference on past its last gauge to its mouth, and the river it joins takes it at every gauge below the join, at its own wave's speed from there, and so on down (#159). Where a gauge on the way is one of the Delta's live inputs, the Delta's run takes the same difference there. A change before the cycle's window (14 days back) is not seen.
- **`change: "levee-breach"`** (no `block`):
  - `island`: an island in the region's `islands.toml`;
  - `at`: when the levee fails, UTC;
  - `width_m`, `invert_m` (optional): the breach's width and the level of its bottom, m NAVD88, in place of the island's own;
  - `start_width_m`, `widen_min` (optional, #159): a breach that opens this wide and widens to its width over this many minutes (1 to 2,880), in place of the island's own (`breach.start_width_m`, `breach.widen_min`), if it has them; without either, the breach opens at its full width.

  The island is added to the Delta's run as DWR adds its own restoration breaches: a basin with its area against level, starting nearly dry, 0.15 m over its floor (`START_DEPTH_M`), behind a weir that opens at `at` (fdmr_plugins.dsm2.breach). A widening breach's rule ramps the weir's width as it opens (`gate_width`). It fills through the breach, then takes and gives water on every tide. A breach runs on our own solver.
- **`change: "river-breach"`** (no `block`, #159):
  - `site`: a site in the region's `river_breaches.toml`;
  - `at`: when the levee fails, UTC;
  - `width_m` (optional): the breach's width, m, in place of the site's own.

  A rough guide: the routing model is not a flood model (specification 7.6). The breach is a sink on the river at its place, its flow by the same weir law as a Delta breach (DSM2's, as our own solver's gates take it), between the river's level there and the floodplain's, a pool filling by its area against level. The river's level is its named gauge's (datum and gauge height, measured; after the last reading moved by the channel's depth for the flow), with the site's offset. What the breach takes is carried down the river as a smaller flow, past any join and into the Delta, as a changed release is (fdmr_runner.scenario).

  `river_breaches.toml`: `[site.<id>]` with `name`, `reach`, `at_m` (m along the reach), `crest_m` (the breach's bottom, the region's datum), `width_m`, `coef`, `open_min` (optional, 60), `level = { gauge, offset_m }`, and `[site.<id>.floodplain]` with `levels_m` and `areas_m2` (rising; the first level the floodplain's floor). A number may be written as `{ value, source, note }`.

**Sending to the runner.** The editor POSTs the specification to `runner/whatif`, relative to the app's root: `/sturgeon/<region>/runner/whatif`. It sends `Content-Type: application/json` and `Authorization: Bearer <owner's key>`. The runner's side is `fdmr_runner.whatif`, behind the viewer's Caddy (runner/web/Caddyfile).

| The runner answers | Meaning | What the editor shows |
|---|---|---|
| `202` with `{"id", "status": "queued", "status_url"}` | Queued | That it is waiting, then follows it (below) |
| `400` with `{"error", "problems": [...]}` | The specification is not valid | Its problems |
| `401` or `403` | The key is missing or refused | That the key is refused |
| `404` or `405` | No such endpoint | That the runner does not take what-ifs |
| `411`, `413` | No length given, or larger than 1 MB | That it failed |
| `429` | Five what-ifs are already waiting | To try later |

`GET runner/whatif/<id>` (`status_url`, relative to the app's root) gives the job's status; anyone may read it. Its fields are `id`, `status` (`queued`, `running`, `done`, `failed`), `region`, `title`, `received`, `edits` (how many), and then `started`; `finished` and `seconds`; with `done`, `published` (the file set's folder, relative to the app's root, such as `data/sf-bay-delta/whatif/<id>/current/`) and `edits` (each edit's outcome, below); with `failed`, `error`.

Jobs run one at a time, every five minutes at most, and only while no cycle is running: the owner's first, then visitors' menu requests, then spare-time runs, each the oldest first. One that reaches the Delta runs the Delta again, which takes up to an hour. A job's status also gives `who` (`owner`, `visitor` or `spare`) and, for a menu item, `menu` (`region`, `item`, `period`).

**The visitors' menu (#159).** `regions/<region>/whatif_menu.toml` lists ready-made what-ifs: `period_h` (6: a run is kept for the 6-hourly cycle's period, UTC blocks), `visitors_may_ask`, `note`, `[spare]` (`enabled`, `busy_below`, `quiet_min`) and `[[item]]`s, each `id`, `title`, `change` (`dam-release` with `reach`, `flow_m3s` and `hours`; `levee-breach` with `island`; `river-breach` with `site`). An item is made into a specification when it is run, its release or breach from the start of the current period.
- `GET runner/whatif/menu/<region>`: `{"format": "fdmr-whatif-menu", "region", "period", "visitors_may_ask", "note", "items": [{"id", "title", "change", "state", "whatif", "place"}]}`. `state` is `none`, `queued`, `running`, `done` or `failed`, for this period's run of the item; `whatif` its id; `place` its place in the queue while it waits.
- `POST runner/whatif/menu/<region>/<item>` (no body): `200` with `{"id", "status", "status_url", "shared": true}` if the item has a run this period (whoever asked for it); else `202` with `"shared": false`, queued, with the owner's key always and without it only where `visitors_may_ask` (else `403`); `404` for no such item; `429` if the queue is full.
- **Spare-time runs:** with nothing waiting, no cycle running and the host quiet (every sample of its processors' use over the last `quiet_min` minutes below `busy_below`), the worker queues the next item without a run this period, in the menu's order.

The viewer's menu has a "What-ifs" group listing the items: a finished one opens at `?whatif=<id>`; one waiting or running says so and is checked every 30 seconds; one not run yet has "Run it" where visitors may ask, and otherwise waits for spare time.

**Following a what-if.** The editor follows the what-if it sent last, and keeps its id and `status_url` in that browser, so a reload carries on following it.
- **While it waits or runs:** the editor asks for its status every 45 seconds.
- **Once it is done:** the editor shows each edit's outcome, made or not and how or why, and links to the map at `?whatif=<id>`.
- **If it fails:** the editor shows its `error`.

The editor also lists the region's published what-ifs (`data/<region>/whatif/index.json`), each linked to the map.

**Events in the editor.** The editor offers the two scenarios as events: a dam's release, and an island's levee breach. They change no block.
- **Which reaches can take a release:** the editor reads them from the region's `region.toml`, by the runner's own rule. That is a river reach with a release gauge (`role = "release"`); one that joins another river carries its change on into it (#159).
- **Which islands can be breached:** those in `islands.toml`. A breach's width and bottom default to the island's own.
- **When each happens:** times are typed in UTC.
- **"Propose as a change":** an event has no place in the region's data, so the patch lists it at the top for doing by hand.

## What-ifs (#130)

A what-if's result is a cycle like the live one, in a folder of its own beside it: `data/<region>/whatif/<id>/current/index.json`, with the same files. The viewer opens it at `?whatif=<id>` (with `region=` as usual) and says it is a what-if. Its `index.json` adds:

```
"whatif": {"id": "20261129T2140Z-a1b2c3", "title": "...", "received": "...", "base": {...},
           "edits": [{"edit": "river: release set to 600 m3/s", "made": true, "how": "..."},
                     {"edit": "delta: port ...", "made": false, "why": "..."}],
           "assumptions": ["the Bay, the coast and the canals are the live forecast's: ..."]}
```

**How each edit is made.** The region's data are copied for the job, and:
- a `value` is set in the copy where `file` and `at` say, as "Propose as a change" sets it;
- a `law` is made where the runner chooses that law: a river reach's channel or dispersion (as a trial runs other maths), and the Delta's flow (`saint-venant-preissmann`: our own solver, the reach's `flows` in region.toml, before #180 dsm2.toml's);
- a `port`'s input is not changed;
- a `part` and a `carve` as above (#178);
- the scenarios as above.

Each edit's outcome says whether it was made, and how or why not. If none could be made, the job fails.

**What runs.** The rivers always run again. The Delta runs again only where the what-if reaches it: a breach, a release carried into one of its inputs, an edit to its data or its flow law, or a part of it edited or carved (#178). An open-data network (the Rhine-Meuse's) runs again where a part of it is edited or carved; otherwise its live run is linked in, as are the Delta's, the Bay, the coast and the canals. A what-if that carves a block adds `blocks` to its `whatif`: each carved block's `id`, `type`, `carved_from`, `reach`, `name`, `parts`, `laws`, `values` and `ports` (its cuts: `id`, `kind` `cut`, `joins`, `role` `shares`, `where`, `quantities`), for the viewer and the editor. Nothing of a what-if goes into the prediction ledger.

`data/<region>/whatif/index.json` lists the region's what-ifs, the newest first: `{"format": "fdmr-whatifs", "whatifs": [{"id", "title", "finished", "path", "edits"}]}`. `path` is relative to that folder. The newest ten are kept.

**The quick look (#193).** The editor's "Quick look" posts the same edits, with the owner's key, to `runner/whatif/quick/<region>` (fdmr_runner.whatif, fdmr_runner.emulator). Nothing is queued or run: the emulator, trained on the model's own Delta runs, answers at once on the newest Delta run. It takes a `dam-release` (the change from the release's last measured flow, reaching the Delta's input `travel_days` later, regions/<id>/emulator.toml) and `changes`, each `{"flow", "add_m3s", "from", "to"}` on one of emulator.toml's flow groups (a withdrawal group's change is more taken out). Breaches, gates and anything else are for the full run. The answer gives `run` (the Delta run it starts from), `days` (PST, DSM2's days, from three days before the first changed one), `changed_days`, `stations` (per CDEC site, `model`, the full run's daily mean EC, and `whatif`, it moved by the emulator's change, uS/cm), `x2` (`model` and `whatif`, km, placed as CX2 between emulator.toml's `[x2] sites`), `net_flow` (`model`, `whatif`, m3/s), `skill` (from the hold-out check's `skill.json`: `scored`, `min_nse` from emulator.toml, `x2_rmse_km` on typical days, and `stations`, each answered site's typical-day `nse` and `rmse`), `low_skill` (each site left to the full run, under `min_nse` or not scored: `site`, `name`, `nse`; such a site is not in `stations`; unscored, every site is here), `x2_low_skill` (X2's sites among them, when any: X2's `whatif` is then null), `inside_envelope` with `outside_envelope` (each input beyond the training's range on a changed day: `input`, `days`, `lowest`, `highest`, `range`) and then `defer`, `edits` (each made or not, and why), `seconds` and `note`. 404: no emulator for the region; 409: it cannot answer (`error`).

**Proposing as a change.** The editor turns the edits into a patch to the region's own data files, ready for `git apply` in a checkout and a pull request. A `part` or a `carve` is listed at the top for doing by hand: its values go in `parts.toml`, a carve in a descriptor of its own, as the runner writes them.
- **What it reads:** the files under `region-data/<region>/`, the build's copy of `regions/<region>/**/*.toml` (ui/vite.config.ts).
- **Where each value goes:** found from `file` and `at`. A law goes to its descriptor's `[block.laws]`; a port's input goes to its `supplied` table.
- **The note:** each changed line gets a comment above it naming the what-if, the old value and the sources it departs from.
- **What it leaves out:** an edit it cannot place exactly, such as a value set as a whole table or one only a JSON file holds. It lists these at the top of the patch for doing by hand.

## The validation page (#131)

The validation page (`/sturgeon/<region>/validation/`) reads:
- the region's `validation/forecasts.json`;
- its `validation/series.json`, once a station is picked;
- its current `index.json`;
- its experiments: `experiments/index.json` and each `<name>.json`;
- its `validation/emulator.json`, if the what-ifs' emulator has been scored (#193);
- `ui/public/validation.json`, the catalogue of its checks, written by `tools/review_data.py` from `tools/validation/checks.toml`.

Where the current index lists more than one model version, the page names each kind of forecast by its version (`live` is the default's, `live:<id>` that version's), so each version is scored on its own, and says which reaches the versions differ on.

**The viewer and the versions.** The map shows the version the address asks for (`?version=<id>`), else the one the browser keeps for the region (`localStorage`, `fdmr-version-<region>`), else the region's default (`ui/src/ui/versions.ts`). It reads the cycle's own `index.json` first; for another version it then reads that version's folder (`path`) as the cycle. A version this cycle does not publish falls back to the default, and the map says so. The Display menu's Model group chooses among them; a choice is kept and the page is opened again on it. A what-if is the default version only.

Both pages find their region from `?region=`, or from the segment of the address before the page: `rhine-meuse` in `/sturgeon/rhine-meuse/editor/`, or the end of an id, `bay-delta` for `sf-bay-delta`. Each loads only its own region's files.

## Field files (`.fdf`)

Little-endian throughout. A file holds one reach for one day.

### Header

| Bytes | Type | Content |
| --- | --- | --- |
| 4 | bytes | magic `FDF1` |
| 2 | u16 | major version: 1 for legacy fields; 2 for the required compatible transport correction |
| 2 | u16 | minor version (0) |
| 2 | u16 | length of the reach id, then that many bytes of UTF-8 |
| 1 | u8 | dimensions: 1, 2 or 3 |
| 4 | u32 | elements: channel segments (1D) or mesh nodes (2D, 3D) |
| 4 | u32 | layers: 1 for 1D and 2D; the depth axis is always present (specification section 4.1). A mesh reach's layered fields (version 1.2) are a 3D file: its layers, surface first |
| 4 | u32 | time steps in this file |
| 8 | i64 | time of the first step, seconds since 1970-01-01 UTC |
| 4 | u32 | step length in seconds |
| 2 | u16 | number of fields |

Then one descriptor per field:

| Bytes | Type | Content |
| --- | --- | --- |
| 2 | u16 | length of the name, then the name, UTF-8 |
| 2 | u16 | length of the unit, then the unit, UTF-8 (SI) |
| 1 | u8 | encoding: 0 = f32, 1 = i16 quantised |
| 8 | f64 | scale (quantised only) |
| 8 | f64 | offset (quantised only) |

### Data

The fields follow in descriptor order. Each field is `steps x layers x elements` values, with the element index varying fastest.

- An `f32` field stores values as they are.
- An `i16` field stores `q`, where `value = offset + scale * q`. The writer picks `scale` and `offset` from the field's range, so the rounding error is at most `scale / 2`. `q = -32768` means "no value".

### Standard field names

| Name | Unit | Meaning |
| --- | --- | --- |
| `flow` | m3/s | Flow through the element, positive downstream (1D) |
| `velocity` | m/s | Mean velocity along the channel, positive downstream (1D) |
| `u`, `v` | m/s | Eastward and northward velocity (2D, 3D) |
| `volume` | m3 | Water volume of the element |
| `area` | m2 | Cross-section area (1D) |
| `dispersion` | m2/s | Longitudinal dispersion coefficient (1D) |
| `lateral_mixing` | m2/s | Lateral mixing across the channel, ε = (0.145 + (U/u*)(W/d)^1.38 / 3520) d u* (Deng et al. 2001; 0.23 d u* before #145) (optional; with the geometry's `width_m`, a reader spreads parcels by the cross-channel shear, issue #29) |
| `storage_ratio` | 1 | Dead-zone ratio β, the groyne fields' share of the cross-section (optional; a river reach with groyne fields, issue #27; `fdmr_plugins.river_routing.storage`): a reader holds a share β/(1 + β) of the parcels in storage, so a cloud lags the water by about β (van Mazijk 1996) |
| `level` | m | Water surface elevation against the region's datum |
| `depth` | m | The water's depth over the bed (a place's field: listed in `bed_fields`) |
| `temperature` | degC | Water temperature |
| `salinity` | psu | Salinity |
| `ssc` | mg/L | Suspended sediment concentration |
| `bed_mud` | kg/m2 | Sediment settled on the bed (a network channel with a sediment run) |
| `erosion` | kg/m2/s | Rate the settled sediment is scoured back up |
| `net_velocity` | m/s | Velocity averaged over the tides, for the net-flow display |
| `flow_up`, `flow_down` | m3/s | Flow at an element's upstream and downstream ends, positive downstream (1D networks, where flow changes along a channel with the tide) |

A reader may ignore an unknown supplementary field. A field required to interpret the physical carrier cannot be treated as supplementary: the compatible transport correction uses binary major version 2 so older readers refuse it. Other changes to the meaning of existing bytes likewise require a new major version. This binary version is separate from the JSON publication index's version above.
