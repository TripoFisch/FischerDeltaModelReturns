# Can an explicit salinity input survive the open network calculation?

Registered December 27, 2026 UTC on 2ed46c9b2ff207db2016f5c91cc039b53dd7b121.
The [unit audit](audit.json) found that the solver treated nominal
salinities like 33.4 as chloride in mg/L. The field writer correctly
converted that small chloride concentration back to 0.06034. The
[earliest release](../../../docs/release-2.0.0.md) specified 17.6 and
38.5 in salinity units for the Bosporus. The three new networks arrived
in that release, with their own coherent sets of fixed sea and river
endmembers. The [inlet evidence](protocol.md) and source literature
support correcting the dimensions. Exact calibration of each fixed
value, particularly freshwater and brackish inlets, remains unknown.

## Intervention and controls

Keep the constants unchanged as numerical assumptions on the salinity
scale in **all three** affected networks. Mark every one explicitly as
salinity. Convert exactly once, on input, to the solver's approximate
equivalent chloride using the inverse of the existing publication
conversion. Legacy fixed values and station chloride remain mg/L. Allow
no magnitude inference. Reject conflicting units, invalid or negative
concentrations and ambiguous station definitions. Preserve depth, flow,
geometry, mixing settings, history, rollback and the separate two-layer
experiment. Do not change any fishing rule.

Use [the original tables](original.json) as controls for all nine
regions. Check both the sea and river path, the initial channel
concentration, an observed series and the publication conversion.
Every marked source must return its specified value within 1e−10 on
the salinity scale. Require unchanged legacy chloride and measured
series, no other regional edits and an unchanged standard seawater
check. Exercise the altered networks through actual transport and
file readback separately. Require the regression suite and publication
comparison before recommending production. Do not treat physical
unit consistency as a forecast score. No competing forecast, held
measurement or biological response is tested by this engineering check.
