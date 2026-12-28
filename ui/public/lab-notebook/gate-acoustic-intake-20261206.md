# Independent Gate currents: historical USGS archives retained; contemporary buoy currents rejected

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-acoustic-intake-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

All three historical USGS ADCP archives are retained for a matched benchmark. The contemporary Bar buoy has zero quality-eligible current intervals: all 2,007 target-window intervals are flagged bad/sensor issues. No acoustic model score or physics adjustment is claimed.

## Question

Which independent acoustic measurements can support the Gate current investigation without treating bad data, estimated boundaries or unmatched historical clocks as observations?

## Method

Freeze source, time/depth/component and quality rules before inspecting current values or USGS headers. Preserve all existing radar scores.

Retain the original CDIP ASCII arrays, variable metadata and archive catalog. Audit quality and sample bounds independently using a separate standard-library parser.

Download all three USGS campaign archives, verify declared byte lengths and SHA-256, and inventory all 59 first headers while retaining raw/processed distinctions. Do not convert unresolved clock timezones or score unmatched model years.

## Measured

Target-window and retained-deployment snapshot quality counts, time bounds, declared sensor versus bottom depth and archive availability.

USGS archive/member counts, first-header cell spacing, averaging and velocity-reference indicators; raw receipt identities.

## Results

CDIP has 9,169 records, all primary 4 (bad), secondary 1 (sensor issues). The fixed 21 November–5 December 2026 UTC window contains 2,007 intervals and zero eligible good or good-plus-not-evaluated observations. Independent parsing confirms the exact counts.

The buoy current depth is 0.75 m below the surface, not its 16.46 m bottom depth. Each current observation spans 64 seconds, nominally every ten minutes. No model score was computed.

USGS release inventory: 18 March 2016, nine June 2016 and 32 February 2017 ASCII files. The paper reports seven usable June transects; reconcile before scoring. Captured headers have 50 cm cells; some exported ensembles are averaged. First velocity references are bottom-track in 55 files and GGA in four.

The current-data exclusion confirms the earlier CDIP warning already in the whole-system attack plan. The compact public intake reproduces offline; complete USGS archives remain retained outside the repository and available from the source URLs.

## Physics

Measurement depth, time, quality and reference conventions are explicit. Neither rejected buoy readings nor estimated unmeasured ADCP regions establish true currents.

## Prediction

No acoustic comparison with a matched historical model or forecast has yet been performed. Intake success and strict quality rejection are not predictive skill.

## Decision

Exclude the flagged buoy currents from this replay. Continue all three USGS campaigns under issue #256, including historical forcing, timezone and geometry checks. Use the general elevation contract in #254 and keep structure mixing/pollutant storage in #255 linked to existing pool work #200.

## Limitations

USGS first-header inventory is not a full transect parser or independent model validation. Individual ensemble clock timezone, gaps, navigation and averaging still require verification.

Surface, bed and shallow margins require extrapolation for whole-section discharge; retain that estimate separately from measured support. All three campaigns target spring tides.

NOAA 2012 bin/depth coverage is a verified archive lead but raw usable profiles remain unverified. Current 2026 source fields cannot be scored against 2016–2017 observations as date-matched.

The CDIP deployment catalog and bad-data flags describe this retained snapshot. Future repaired products or good historical deployments need new frozen windows and provenance.

## Reproduction

Run python tools/validation/gate_acoustic_currents/reproduce.py --output acoustic-intake-check.json. Python 3.11+, standard library only; no network.

The public evidence includes full CDIP arrays/metadata, independent quality audit, all 59 captured USGS headers, original README and raw download receipts. See the detailed report for what those excerpts cannot reproduce.

## Record history

- 2026-12-06 · Frozen intake followed by independent quality audit and retrospective write-up. No model score or deployment change. Organized new work into issues #254–#256 with links to existing work.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-acoustic-intake-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-acoustic-intake-20261206.json)
