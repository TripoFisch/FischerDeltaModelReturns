# Rhine sea-mask repair and truthful regional water placement

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/regional-domain-repair-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

The Rhine sea admitted land from positive bathymetry. The provider mask removes 757 unsupported nodes and preserves all common-node fields across 169 hours. Correct support also reveals three missing network-to-sea interfaces, now explicitly degraded; display-only placement separately removes ambient land symbols in Rhine and Columbia.

## Question

Are reported land particles caused by display placement or by an unsupported upstream model domain, and can the correction preserve field indexing without inventing missing connections?

## Method

Retain published geometry and a read-only source-cache snapshot with matching before/after hashes. Fetch the official Copernicus static binary mask separately from bathymetry.

Apply the surface mask and existing ownership exclusions, rebuild mesh indices and verify every retained hour against unchanged common-node fields. Check representative land and offshore points, connectivity, provider land centres, coordinate identities and candidate native publication.

Independently classify deterministic UI positions against the reviewed regional basemap water. Keep this cartographic constraint separate from the physical sea wet mask and actual tracer state.

Recompute every Rhine network-to-sea handoff on the corrected mesh. Retain missing interfaces and distances rather than extending endpoints or inventing water.

## Measured

The retained static bathymetry is finite at all 3827 points; reported towns carry 21.202 m bathymetry despite provider-mask land and missing dynamic fields.

Native candidate 21 focused tests pass and 16 FDF flow/quality files have coherent 2013-node indexing. Two later handoff tests cover total/partial/supported geometry status.

Independent UI probes check 19500 network samples and 11122 old-mesh positions; GEOS checks all 23023 retained positions. These are geometry diagrams, not browser performance measurements.

Separate basemap coverage staging passed all 39 nonempty boundary-tile probes for Columbia, Rhine-Meuse and San Francisco Bay–Delta. The archives are staged, not activated by this experiment; these map boxes change display context only.

## Results

Rhine mesh 2770→2013 nodes and 5246→3748 triangles. Area 8203.866→5861.259 km². Basemap nonwater overlap 1954.769→11.449 km², a cartographic diagnostic at coarse provider resolution.

All 169 hours are retained. Every field at common supported nodes is bitwise unchanged; nonfinite current and salt node-hours each fall 127933→0. Bathymetry is unchanged.

All four reported town controls and unsupported Grevelingen are excluded; two offshore controls remain. No provider-masked grid centre lies inside a corrected triangle, and the mesh remains connected.

All three prior cuts disappear: Nieuwe Waterweg, Hartelkanaal and Western Scheldt endpoints are 2026 m, 5192 m and 175 m from supported sea geometry. Explicit expected-channel metadata and index problems now report total or partial missing interfaces.

Outward network parcels at an unconnected external outlet are accounted in to_sea, meaning out of the network. They are not transferred into the sea mesh.

Retained ambient network symbols are all inside supported cartographic water: 150 Rhine and 2 Columbia unsupported centreline samples are omitted explicitly. Actual tracer state is neither moved nor hidden.

## Physics

The provider binary mask defines supported sea cells; positive bathymetry is insufficient. Correcting support removes false wet geometry while preserving common-node fields. It exposes unresolved cross-reach transport gaps instead of fabricating their closure.

## Prediction

No observed current, salinity, dye or forecast skill was scored. The 169 retained provider hours are a same-input indexing and missing-data control.

## Decision

Promote the provider wet-mask/cache/index repair and truthful display/interface status after CI. Keep all three unsupported Rhine handoffs explicit and pursue their geometry and transfer validation under issue 148; do not adjust boundary operators or invent endpoint extensions.

## Limitations

The provider resolution is approximately 1.5–2 km and does not resolve exact banks or narrow waterways. Grevelingen is real water but unsupported by this sea product.

Three river-to-sea transfer paths remain absent. Domain repair is not complete Rhine plume transport. Issue 148 tracks the remaining work; boundary-operator reevaluation is separate.

Columbia mean hydraulic widths, physical cross-sections, upstream Cowlitz routing and backwater physics are unchanged. Cowlitz measured inflow already enters at its mouth.

The display mask is a Protomaps/OSM snapshot at zoom 12; it is not a hydraulic wet mask. Plots show deterministic source coordinates, not live browser frames or forecasts.

Preparation failures and auditor corrections remain retained. No failed model candidate or outcome was removed. Basemap expansion activation belongs to later release verification.

The outlet accounting conclusion is a source-path review and UI regression, not a native particle release experiment or a measured exported dye amount.

## Reproduction

For notebook-only downloads, follow PUBLIC-DOWNLOADS.md: download public-downloads.json and restore_public_downloads.py, reconstruct and verify the exact frozen package, then run its original reproduce.py. No checkout is required for this offline source-domain audit.

Run python tools/validation/regional_domain_repair/reproduce.py with NumPy/SciPy/h5py/Shapely to verify hashes and replay all 169 hours plus unsupported-handoff geometry from frozen inputs.

Run python -m pytest python/tests/test_sea.py python/tests/test_display_water.py python/tests/test_handoff.py -q with the built native binding. See README for candidate-source lineage and display probe commands.

## Record history

- 2026-12-06 · Retained source diagnosis, 169-hour candidate audit, all preparation failures and independent display checks. The corrected wet domain exposed three missing river-to-sea cuts; this negative result is reported explicitly, with degraded status and issue #148 follow-up. No endpoint extension or boundary calibration was made.
- 2026-12-06 · Added exact compact staged basemap receipts after all three extractions and 39 tile probes completed. Promotion and live cache verification remain release tasks; model domains and field values are unchanged by these map assets.
- 2026-12-06 · Packaging-only follow-up: expose all 58 frozen files and their unchanged manifest through notebook downloads. Gzip wrappers and byte-identical script text copies restore the original bytes; the download map and helper verify both download and original hashes. No source, result, original README, model or scientific rerun changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/regional-domain-repair-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/regional-domain-repair-20261206.json)
