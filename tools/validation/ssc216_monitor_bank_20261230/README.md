# Which site does the channel represent?

Read the [geometry protocol](protocol.md) and [station identity check](identity.md) together. A location in the older sampling record can identify a useful cross section without identifying a sensor installation. At Turner Cut the archived California location lies outside mapped water. The USGS point is on water, but the two records describe different agencies and no common intake has been verified. The 2014 reference to USGS telemetry cannot establish which instrument was active in 2026.

## Evidence limits

The March 2025 DWR terrain and centerlines, map water, and projected distance convention are described in the [earlier terrain study](../ssc216_section_20261230/README.md). The overlay station table was matched to the earlier saved hash. Only coordinate and date metadata were used from [the field archive](../delta_ssc_field_20261230/sources.json). On Old River the USGS monitoring-location catalog names NAD27 as the original datum. The sample rows use NAD83 and agree numerically with the published geographic point. We used the reported sample coordinates without applying a second datum transformation. Do not attach metre precision to this comparison.

The independent shoreline lines in the retained California sensitivity file have no local coverage. The original refusal on this missing layer is recorded in the notebook. Distances to that source remain null. The second mask is the earlier OpenStreetMap-derived display-water polygon. See [the previous credit and source notes](../ssc216_section_20261230/README.md) for © OpenStreetMap contributors and California's sensitivity shoreline. No new aerial image or survey is asserted.

Vertical elevations are in metres relative to NAVD88. Depth depends on the surface in each sensitivity cut. In particular an elevation of minus 4 m is not a measured depth. A local relative speed assumes uniform slope and roughness over connected water. The 100 m position rule concerns disagreement along a reach. It does not cover lateral instrument offset.

## Offline reproduction

Require the earlier terrain Python environment, V set to tools/validation, INPUTS with the original two geospatial archives, WEB with the archived USGS field responses, TURNER with the [previous location metadata](../delta_turner_maps_20261230/README.md) in its web subdirectory, and OUT as new scratch. The study reads those archives without modifying them.

~~~sh
GEO=$V/ssc216_monitor_bank_20261230
export PYTHONPATH="$GEO:$V/ssc216_section_20261230:$V/delta_turner_maps_20261230:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$GEO"/check_*.py
python -B "$GEO/profiles.py" "$INPUTS" "$WEB" "$OUT/profile.json"
cmp "$OUT/profile.json" "$GEO/results.json"
python -B "$GEO/id_check.py" "$WEB" "$TURNER" "$OUT/identity.json"
cmp "$OUT/identity.json" "$GEO/identity.json"
~~~

This is an identification screen. The catalog supplies station coordinates and their uncertainty. California's Turner page supplies a station operator and sensor-specific agencies. The Rough and Ready Island point in the overlay belongs to a landmark, and the matching USGS station's stated uncertainty is one arcminute. A six-metre separation of the rounded locations cannot resolve a channel choice.
