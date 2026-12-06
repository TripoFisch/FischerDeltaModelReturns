# Full USGS Gate audit and one historical native-current diagnostic

**The observations are useful, but ingestion alone does not establish model
improvement.** All files are retained. The February snapshot is an honest,
historically coincident diagnostic under stated timing/coordinate assumptions.
The strict same-support benchmark remains gated.

## Full-source data checks

| Campaign | Raw / paper transects | Exported ensembles | Exported depth bins | Finite measured vectors with valid navigation |
| --- | ---: | ---: | ---: | ---: |
| March 2016 | 18 / 18 | 31,070 | 5,116,104 | 1,472,032 |
| June 2016 | 9 / 7 | 12,345 | 2,073,960 | 232,005 |
| February 2017 | 32 / 32 | 9,843 | 1,653,624 | 683,208 |

These are raw export counts, including duplicate/appended content, not independent
observations or accepted score pairs. In total, 53,258 ensembles contain 8,843,688
bins. March has 4,834 ensembles without valid geographic navigation. All observed
finite horizontal components lie within their exported measured-middle bounds;
many exported cells are sentinel-filled. Percent-good is retained rather than
silently converted to a binary good-data claim. February's 9,843 ensembles all
average five acquisitions; assigning every exported record a one-second interval
would be wrong.

Three March files concatenate a second header/configuration section. File 023's
second section (09:53:17–10:17:41 PST on 22 March) is appended again to file 027
after its 11:49 end, causing a backward jump. The audit verifies **1,335 exact
byte-identical ensemble records across those two files**. No duplicate was
silently removed. Section boundaries and original hashes permit a future explicit
processing decision.

## Clock check and June reconciliation

The original authors' appendix tables explicitly use **Pacific Standard Time**
for all three campaigns. This supports UTC = PST + 8 h, including March and June;
using daylight-saving Los Angeles time would shift them by an hour. A conservative
both-endpoints-within-60-seconds comparison matches 53 raw files directly to the
minute-resolution tables. Exceptions include the two extra June files, concatenated
March files, and a February start 60.97 seconds from the published start.
Those exceptions remain visible; the table check does not repair sample clocks.

The seven June table rows correspond to GGA files **001/002** and all five BT
files. GGA files **003/004**, spanning approximately 07:12–08:01 PST, are absent
from the paper's seven usable transects. They remain fully decoded. The retained
paper does not give a file-specific reason for their absence, so none is invented.

June has **8,104 repeated header-clock records**, with different ensemble content,
and **358 reversals in elapsed time**. Reconstructing time as first timestamp plus
elapsed time therefore does not resolve the problem: endpoints agree exactly,
but interior disagreements range up to **3,336.42 seconds** in one file. Endpoint
closure alone is insufficient. Both original clocks and candidate elapsed-time
diagnostics are retained; neither a one-Hz reconstruction nor endpoint rescaling
was applied.

February is substantially cleaner: every file has increasing clocks and elapsed
time agrees with header-clock differences to floating precision. Its ordering is
usable. The remaining averaging-interval uncertainty is distinct from June's clock
defect. Five-acquisition records do not explicitly export integration bounds;
neighboring start differences vary, so a fixed five-second interval is not asserted.

## Discharge and depth check

The measured middle contribution remains separate from estimated top, bottom and
bank contributions. June bin-discharge sums agree with **increments** in the
cumulative middle leader to at most 0.15 m³/s on the checked valid increments,
consistent with export rounding. They do not agree with the cumulative leader
value itself. This establishes why summing leader rows would overcount flow.
Other campaigns retain larger residuals and gaps in the audit; that June check
is not a universal water-budget closure claim.

For example, the raw June 09:22 section ends with measured-middle -41,740 m³/s,
estimated-top -23,174 m³/s and estimated-bottom -5,345.3 m³/s, plus separate
shore estimates. Treating its estimated surface portion as a direct observation
would materially change the claimed evidence. Source depths (about 1–85 m in
exported cells) are relative to the moving surface, not NAVD88 bed elevations.

## Historical source availability check

The actual NCEI monthly catalogs contain 56 March, 28 June and 55 February
campaign-date hourly field objects, plus station files. The old layout places
files directly in month directories; attempted day directories returned 404.
Those failures were retained and are not interpreted as missing historical data.
AWS 2016/2017 prefixes are empty, but that does not characterize NCEI.

Native DDS/DAS and actual time values were retrieved for all three campaigns.
The old file epoch is **days since 2013-01-01 UTC**, with 20 sigma layers,
54,120 nodes and 102,264 triangular faces. Reusing a current-source time decoder
without checking that epoch would be unsafe. WCOFS's documented record begins
in 2021 and does not overlap these campaigns. Historical boundary/met forcing
inputs were not reconstructed; the comparison uses archived operational output,
not a new hindcast. No 2026 current is compared to a 2016/2017 observation.

## Separately frozen snapshot comparison

The first February transect is compared with the actual **27 February 2017,
18:00 UTC** native nowcast, using all ensemble starts within ±5 minutes. The
122 profiles occupy 12 native faces. Of 20,496 exported bins, 10,507 lack finite
observed horizontal components; 9,989 measured bins remain before model support,
and 131 fail complete model depth/layer support. The final common panel has
**9,858 pairs**, with time offsets -298.45 to +295.52 seconds.

| Depth panel | Pairs | Raw native vector RMSE (m/s) | Zero RMSE (m/s) |
| --- | ---: | ---: | ---: |
| All depths | 9,858 | 0.684224 | 1.196634 |
| 0–2 m | 122 | 0.747400 | 1.624195 |
| 2–10 m | 1,952 | 0.671303 | 1.551880 |
| 10–30 m | 4,483 | 0.501598 | 1.198317 |
| 30–60 m | 3,301 | 0.877088 | 0.896943 |
| 60 m and deeper | 0 | unavailable | unavailable |

Overall model-minus-observed east/north bias is -0.022600 / +0.139805 m/s;
speed bias is +0.021604 m/s. The small aggregate speed bias hides structure:
speed bias is approximately **-0.51 m/s above 10 m** and **+0.53 m/s at 30–60 m**.
These panels combine changing positions along a moving transect, so they do not
isolate a vertical-shear error at a fixed station.

Giving each ensemble equal weight produces overall raw/zero RMSE
**0.640526 / 1.102447 m/s**. The important harm is the 30–60 m equal-ensemble
panel: **0.899356 / 0.809833 m/s**, so raw is worse than zero there. The secondary
percent-good-100 panel retains 9,653 pairs and gives overall raw/zero
**0.681151 / 1.205109 m/s**; its deep equal-ensemble harm also persists.

This comparison assumes that USGS geographic coordinates and the native grid
share the conventional GPS geographic basis; the release does not document the
realization/accuracy. It uses ensemble start as nominal time and an instantaneous
model snapshot, not manufactured five-ping bounds or temporal averaging. Thus it
demonstrates that a defensible historical diagnostic is feasible, and identifies
depth/support concerns, but **does not establish accepted historical overall
skill or any forecast gain**. No correction or production change is admitted.

## Verification and decision

Fifteen parser/operator boundary tests pass in repository-root pytest importlib
mode. A second raw-token traversal verifies all 59 files and original hashes.
The public scalar audit checks 32,602 quantities with maximum difference
1.42e-14; the compute-only original-source audit checks another 43,848 quantities.
The reviewed nonfinite-interface refusal leaves all snapshot results byte-identical;
all present interfaces/bounds are finite. Initial failures remain in the evidence.

Continue with documented acquisition clocks/averaging bounds, source geographic
realization, explicit handling of appended sections and June time defects, and a
newly frozen multi-hour comparison with temporal brackets. Keep every failed
support case and depth harm. This intake and one spring-tide snapshot cannot
establish a full tidal cycle, spring-neap coverage, an absolute Bay water budget,
or a forecast improvement.
