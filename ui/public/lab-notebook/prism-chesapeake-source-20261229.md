# Can we reconstruct the physical Chesapeake Bay test at Vienna?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-chesapeake-source-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The Matapeake laboratory tide has a usable range at Vienna, conflicting river inputs and an uncertain physical period and position.

## Question

Which forcing, response, geometry and unresolved conditions can be identified in the USACE Matapeake physical tide test for the Nanticoke?

## Method

Separate USACE's model verification sequences from the Nanticoke dye experiment. Transcribe only the physical parameters and check the narrative against Table C-10. The experiment reports 2.6 ft ocean range and 1.9 ft at Vienna under a repeating cosine tide. The reported local average of 2.3 ft is a different quantity. The study includes 32.5 ppt source water and no Chesapeake and Delaware Canal forcing in this test.

Try a bounded download up to 100 MB of NOAA's historical M130 bathymetry as distributed by the Chesapeake Bay Foundation (CBF) public terrain service. Use a fixed UTM 18N grid and record source identity, units, orientation and connectivity. If unavailable, attempt a separate public agency grid with depth and shoreline checks first. Do not fill unmeasured gaps by connecting water across islands. Locate Vienna with NOAA station 8571773 as proxy, then inspect mouth and route. Preserve raw data privately with hashes and acquisition instructions.

## Measured

Publish source conflict, input identities, resolution, distance to wet cells, approximate location and any disconnected upstream sites. Require a connected Atlantic to Vienna route with positive measured depths before computing a water response. Explicitly withhold exact model reproduction if source conditions remain uncertain.

## Results

USACE's 1984 Supplement C documents a fixed bed of about 8.6 acres with horizontal scale 1 to 1,000 and vertical scale 1 to 100. The Nanticoke test used 2.6 ft ocean range. Its 1.9 ft range at Vienna differs from the separate 2.3 ft reference tide.

The narrative's three steady inflows total 23.81 m³/s. The Table C-10 rows give 24.01 m³/s. The historical run used source salt at 32.5 ppt and an inactive canal generator. We did not infer an exact model date or cam period.

The NOAA and CBF proxy had connected water 117 m from the NOAA Vienna location and 79 m from the Sharptown vicinity. It did not support the two upstream source locations. The inshore cut left 13 open side pixels and was excluded before solving a tide.

## Physics

The terrain and station meet the limited criterion for a tide response proxy. The 60 m sample and historic bed do not support an exact reconstruction of source transport.

## Prediction

This source audit is independent of prediction error. It establishes which laboratory quantity can be tested and which remain unknown.

## Decision

Retain the reported range and both versions of the discharges in the laboratory comparison. Withhold dye and salt transport claims.

## Limitations

The physical station and public survey may differ in location, date, roughness, depth and wave forcing. Report a transfer diagnostic, never a measured field score, replication or forecast comparison.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes archived station files, terrain and historical publications.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the reported range and both versions of the discharges in the laboratory comparison. Withhold dye and salt transport claims.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-chesapeake-source-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-chesapeake-source-20261229.json)
