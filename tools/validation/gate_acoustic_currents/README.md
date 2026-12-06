# Independent acoustic measurements: availability before model scoring

This completed intake is not a completed acoustic model benchmark. The frozen
`plan.json` precedes inspection of the buoy current values and USGS archive
headers. The 2026 replay remains retrospective development, not a forecast holdout.
Follow-up is [issue #256](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/256),
using the shared elevation contract in
[#254](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/254).

## Result and decision

**The San Francisco Bar buoy cannot validate this replay.** Its retained current
arrays contain 9,169 records, all provider-flagged `4 = bad`, with secondary
`1 = sensor_issues`. All 2,007 intervals wholly inside 21 November–5 December 2026
UTC have those flags. There are zero eligible observations under either declared
good-only or good-plus-not-evaluated support. No model score or tuning was done.
This confirms the warning already recorded in
`docs/quality/whole-system-attack-plan.md`; it is not a newly discovered outage.

The acoustic current depth is **0.75 m below the surface**, while the retained
deployment's bottom depth is **16.46 m**. The current samples span **64 seconds**,
nominally every ten minutes. Directions are toward, in degrees true, and CDIP
already applies its documented magnetic correction. A current product page or
visible values do not override the provider's bad-data flag. Wave observations
have separate quality flags and are not judged by this current-data audit.

All three USGS ADCP campaign archives were downloaded and their declared byte
sizes and SHA-256 hashes retained. The release contains **18 March 2016, nine
June 2016 and 32 February 2017 ASCII files**. The paper reports seven usable June
transects: that difference must be resolved in the full parser, not silently
discarded. Captured first headers confirm 50 cm cells; some first ensembles have
an averaging count of five. The paper's 1 Hz acquisition rate therefore must not
be assigned blindly to every exported ensemble. The captured first velocity
references are bottom track in 55 files and GPS GGA in four June files; that
reference must be preserved per ensemble. File clock timezone remains to
be established before conversion to UTC and date-matched hindcasting.

The release's measured depth cells, component velocities and measured middle
discharge must remain separate from estimated surface, bed and bank discharge.
Depth below the moving surface is not bed elevation on NAVD88. All three
spring-tide campaigns are retained; they do not establish spring–neap skill.
NOAA's 2012 SFB1202/SFB1203 archive is a follow-up lead, with usable bin coverage
and raw retrieval not yet verified. No historical model comparison is claimed.

## Reproduction and provenance

Run with Python 3.11 or newer; only the standard library is required:

```sh
python tools/validation/gate_acoustic_currents/reproduce.py --output acoustic-intake-check.json
```

The evidence manifest verifies every retained payload. The independent parser
reads original CDIP time/quality arrays and DAS flag definitions without importing
producer code or extracting speed/direction for scoring. The root's separate
numeric-array parse gave the same counts. The reproduction also checks all 59
captured USGS first headers against their archive receipt.

The three original USGS ZIPs total about 90.6 MB compressed and 907 MB expanded.
They remain in the research intake, not in the public notebook. The public
receipts contain exact provider download URLs, byte lengths and hashes, plus all
59 captured first headers and the original README/metadata. Those excerpts do
not reproduce a full transect analysis; download the original releases for that.
The CDIP raw arrays and metadata are small enough to publish completely.

Python urllib initially failed to validate the CDIP certificate chain on this
Windows host. Windows curl using system certificate validation succeeded; TLS
verification was never disabled. Both the initial failures and retained successful
payload hashes remain visible. No alternate observation provider was substituted.

## Sources

- [USGS release, DOI 10.5066/F7639P1N](https://doi.org/10.5066/F7639P1N).
- [Downing-Kunz, Work and Schoellhamer methods and results](https://link.springer.com/article/10.1007/s12237-021-00929-y).
- [CDIP acoustic product description](https://cdip.ucsd.edu/m/products/acm/?stn=142p1).
- [CDIP real-time variable metadata](https://thredds.cdip.ucsd.edu/thredds/dodsC/cdip/realtime/142p1_rt.nc.html).
- [NOAA historical current surveys](https://opendap.co-ops.nos.noaa.gov/axis/webservices/surveycurrents/index.jsp).
