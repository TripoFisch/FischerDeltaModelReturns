# Does the published pool geometry cover the same water as the browser particles?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondpaint-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The display geometry is invalid at three of six mapped pools. Two miss substantial areas even far from their drawn boundaries.

## Question

When the viewer closes each outline fragment as its own polygon, how much mapped water and how many holes change?

## Method

The [edge closure test](pondoutline.md) examined crossing parity. The browser emits a separate GeoJSON exterior for every stored piece. A union can hide holes or leave some islands out even if parity is correct. These checks describe submitted geometry, not actual pixels.

## Measured

Exterior-ring validity, areas, overlaps and containment of 6,963 sample points across six mapped water bodies.

## Results

Registered before comparing these estimates.

Franks Tract, Discovery Bay and McCormack–Williamson use invalid multipolygons. The first two contain gaps in their stored exterior segments.

A geometric repair sensitivity leaves 121 of 1,500 Franks Tract sample points and 265 of 645 Discovery Bay points outside the resulting union. Of these, 105 and 195 respectively lie more than 15 m from the displayed edge. All 1,500 McCormack–Williamson points are contained despite its invalid ring.

The map generator samples original water before simplifying individual pieces. The viewer and editor then close those pieces as separate exteriors. Holding the original sample coordinates fixed separates the display defect from hydraulic transport.

## Physics

Locations sampled from unsimplified water are not guaranteed to remain wet in a representation that closes each fragment as a separate polygon.

## Prediction

Affects geographic interpretation of the displayed pool. No evidence of altered water circulation or measured temperature skill.

## Decision

Reject fragment closure. Reconstruct connected rings with proper holes upstream of simplification and verify the geometry entering the viewer.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

This analysis inspected submitted geometry. It did not render browser pixels. Areas for invalid rings are a geometric repair sensitivity and depend on the polygon repair operator.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_pondpaint.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:35:17.111713+00:00.
- 2026-12-30 · Reject fragment closure. Reconstruct connected rings with proper holes upstream of simplification and verify the geometry entering the viewer. Recorded at 2026-12-30T16:41:11.987242+00:00.
- 2026-12-30 · Pinned the measured outlines, generator and browser consumers to their exact source when the audit ran. Repeated the analysis from the snapshots and verified identical results.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondpaint-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-pondpaint-20261230.json)
