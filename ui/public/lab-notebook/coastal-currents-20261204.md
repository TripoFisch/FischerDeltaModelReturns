# Testing coastal currents after repairing the nearshore join

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coastal-currents-20261204.html) · Bay and coastal interfaces · 2026-12-04 · completed

E1 removes opposing flow at the repaired join and slightly improves radar agreement, but a subsequent transport check finds larger divergence without compensating water-storage change. The candidate is withheld from production. Simple controls still beat its full coastal surface score, and seven-day Gate dye fractions remain unchanged.

## Question

Does edge-resolved normal-flow matching improve current agreement without replacing a geometric defect with distorted currents or misleading flushing claims?

## Method

Plan recorded December 5 06:00:20 UTC (local December 4) before candidate observation/dye outcomes. Candidate E1 chosen solely from diagnosed edge flux inconsistency, with no tangent blend or fitted coefficient. Candidate implementation is the exact tested overlay in commit 2a2d08e.

Original 337 hourly source knots, repaired geometry, Bay donor, levels, diffusivity and storage held fixed. Reconstructed control u/v/level matches prior repaired fields exactly. All 64 prior control trajectories reused only after original spec, binary, geometry and encoded-field hashes pass; 128 new E1 and raw runs preserve all releases.

Radar approximately upper 1 m, hourly mean; primary model 2 m view is an approximation. Report top-level and deeper carried currents separately. Barycentric sampling requires actual wet-triangle containment and one finite mask across all model branches/layers. Nearest-node diagnostic never expands outside this support.

Five consecutive blocks, including late blocks withheld from this campaign candidate selection, are all previously exposed historical dates. Source-overlap panel uses only points inside both source meshes; raw fields retain their existing remapping/coarsening.

Explicit pre-outcome gates prohibit aggregate late-block RMSE increases and regional harms above 5%, and require maxima of speed/gradient no more than twice control. Manually typed amendment timestamp is qualified by a preserved actual-clock receipt; no threshold altered after outcomes.

All three declared clock sensitivities (instantaneous, centered-hour mean, preceding-hour mean) use the same stricter interior support; no best clock shift selected. Independently reread DOP metadata is associated only after exact raw u/v/missingness parity.

Four proxy releases, four November 21 UTC phases, three seeds plus zero-diffusion controls, and 4,096 unit-mass dissolved parcels per case. Every run ends December 5 at 00 UTC without extrapolation; phase ages are 336, 330, 324 and 318 hours. Physical-Gate tags sampled every 300 seconds are distinct from farther-offshore mesh transfers.

After primary radar and dye outcomes, an independent exact piecewise-linear thickness × velocity transport diagnostic was requested. It changes no fields, observations or original thresholds. It checks the divergence theorem and separates midpoint boundary quadrature from the exact product; its timing is explicitly post-outcome.

## Measured

Same-support vector RMSE, component/speed bias, direction errors, pooled correlation magnitude and angle, per-cell temporal-anomaly correlation, fixed block/regional harms and trivial/source/repeat controls.

Per-edge and section discharge residuals, normal/tangent discontinuity, field parity, gradient/roughness/speed bounds, full hourly tracer fates, upstream fractions and export/re-entry distinctions.

All 192 cases and 62,784 hourly ledgers; independent radar arithmetic 42,002 checks/3,312 branch panels; public-archive-only radar reproduction 41,976 checks with zero discrepancies.

## Results

All 66 edge fluxes match within the unchanged tolerance. Independent serialized-field maximum mismatch falls 61,914.92 → 0.003262 m³/s; old section totals were already tight. Maximum speed changes 0.011%, maximum triangle gradient 2.29%; numerical engineering screens pass.

Current continuity improves but remains imperfect: normal RMS 0.097238 to 0.000368 m/s, tangential RMS 0.126992 to 0.083071. Along-boundary roughness RMS rises from 0.075992 to 0.10454 m/s (+37.6%); seam gradient RMS rises 13.3%. Interior gradient is effectively unchanged.

New post-outcome diagnostic: area-weighted RMS divergence of water transport rises from 0.000614787 to 0.000675701 m/s (+9.91%). Across the same 83 seam triangles it rises from 0.00272815 to 0.00401723 (+47.25%); interior RMS changes only +0.00245%. Maximum absolute divergence rises from 0.01944 to 0.03712 m/s. Water levels are unchanged, so the increment has no new storage compensation.

The production midpoint boundary formula reports added global transfer RMS 0.0413 m³/s, but exact integration of the represented thickness × velocity gives 1,210.69 m³/s RMS and 2,510.18 maximum, predominantly land-edge covariance. The independent divergence theorem closes to about 5e−9 m³/s. This is a modeled branch difference, not total coastal flow or an observed leak. The added exact-product RMS is about 0.176% of the baseline signed integrated boundary-flow diagnostic RMS of 687,748 m³/s; that normalization does not make the land-edge residual acceptable or establish physical tidal exchange. It is not literal accumulated water-level drift.

On 258,016 coastal radar pairs over 328 hours, vector RMSE is 0.246919 m/s for raw WCOFS, 0.246376 for the existing correction and 0.245937 for E1. Zero current is better at 0.228959. Model surface correlation alone would conceal this weakness.

Pacifica/Half Moon improves 0.196201 → 0.194896 m/s; northern coast worsens 0.217167 → 0.217352. All supported late-block gates pass with small aggregate gains 0.066% and 0.256%; the coastal near-Gate box has zero support and remains unverified.

On 28,284 identical source-overlap pairs, E1 RMSE 0.192178 vs raw WCOFS 0.198250, raw/coarsened SFBOFS 0.237427 and zero 0.193070. This is local, reused and assimilation-dependent, not a universal model ranking.

On 182,723 pairs with exact prior-day observations, E1 RMSE 0.231681 loses to observed 24 h repeat 0.209277 and zero 0.216600. Bay-owned surface panel has 56,787 pairs: raw SFBOFS 0.260947 vs Bay correction 0.261238 and zero 0.272537; E1 leaves Bay unchanged.

All predeclared clock conventions preserve a small E1 improvement on their common mask. Raw QC reread matches all original values/missingness exactly, and both declared HDOP screens remove zero primary finite vectors; this is geometry screening, not full QARTOD certification.

Every one of 192 dye cases closes mass, with zero lost/unsupported handoff and no exterior-model exit in 62,784 hourly rows. All 64 fixed phase/seed/mode pairs have unchanged day-seven supported outside, ever-exited and ever-returned fractions, including the inconsistent raw-coast diagnostic.

Diffusive day-seven outside means remain 0% for Chipps, 0% for Delta, 26.329% for deep Richmond and 46.708% for Gate-inside. Calendar-end E1 changes are −0.191 percentage points for Richmond (range −1.221 to +1.245) and +0.130 for Gate-inside (−0.854 to +1.147). Zero-diffusion pairs remain unchanged.

Repeated coastal mesh transfers fall in every diffusive Richmond/Gate pair. Richmond mean entries decrease from 3,601.8 to 2,290.9 unit mass and returns from 3,352 to 2,023.5. Gate-inside entries decrease from 8,280.1 to 5,306.6 and returns from 7,874.4 to 4,867.1. These repeated totals are not unique-particle export fractions or proof of observed flushing.

Chipps and Delta do not reach the coastal mesh in these runs. Their retention and inland movement therefore cannot be resolved by changing only offshore correction. Phase/seed ranges remain much larger than the small candidate tail effect.

All public scored vectors preserve exact dtypes and every mask-used value. Sixteen independently valid archives retain complete score evidence and all 192 raw dye trajectories; each is below 8 MB. Public-only reproduction matches every radar panel with zero discrepancies.

Independent final dye audit verifies 192 spec hashes, 62,784 hourly ledgers, 1,013,760 curve/panel checks and all paired/phase aggregates with zero discrepancies. The guarded E1 research wrapper reproduces the frozen candidate over all 337 knots, with 98 native tests passing in that test. This does not establish production-default parity or deployment; E1 is withheld.

The final post-outcome check adds the centered retained water-level tendency on 335 common interior hours. Area-weighted continuity-diagnostic RMS rises from 0.000617832 to 0.000678709 m/s (+9.85%); seam RMS rises from 0.00273233 to 0.00402244 (+47.22%). Seam bed depth reaches only 68.2 m, below the 100 m carrier cap. This confirms the non-promotion decision.

The final production release keeps the original six-section correction. All 337 hourly fields, including both velocity views, exactly match the frozen control; 112 native regression tests pass. Required donor/geometry failures now stop coupled publication, while optional diagnostics remain separate. E1 and E2 are not selected by production.

## Physics

The normal-current jump falls strongly, but exact transport-divergence RMS rises 9.91% across the domain and 47.25% in seam triangles while water levels remain fixed. The production midpoint flux formula hides an added exact-product boundary-transfer RMS of 1,210.69 cubic metres per second. Matching boundary totals is insufficient for a volume-consistent reconstructed current field.

## Prediction

No independent or as-issued forecast improvement is demonstrated. Full-coast surface vector RMSE improves only 0.246376 → 0.245937 m/s and loses to zero current 0.228959. On exact prior-day support, E1 loses to observed 24 h repeat 0.231681 vs 0.209277. Reused historical data and WCOFS radar assimilation limit inference.

## Decision

Do not promote or deploy E1. Its original declared engineering and supported observation gates passed, but the later water-transport diagnostic supplies a new physical reason to withhold it. This is an openly recorded post-outcome scientific veto, not a retroactively claimed preregistered failure. Preserve all results and require a volume-consistent reconstruction before further promotion.

## Limitations

Historical mosaics and already examined dates are not independent holdouts or as-issued forecasts. The exact retained forecast cycles are too late for a genuine 1–3 day verification. No general 14 day accuracy claim.

Radar upper 1 m/time mean differs from instantaneous model 2 m/top-level and deeper dissolved carrier. Correct hourly-label averaging convention is unresolved. Surface agreement does not validate deep tracer transport.

WCOFS may assimilate radar. Original adapter retained u/v only; reread DOP screens do not constitute full QARTOD or independent instrument validation. Original status says 317 cached hours while actual frozen NPZ has 338; actual arrays/hashes govern.

Supported current-outside, cumulative ever-exit/return, repeated offshore handoffs and censored exterior loss are different. No permanent-export probability or calibrated confidence interval is claimed.

Exact user click coordinates are unavailable; these are frozen prior proxy releases. Three seeds/four phases describe numerical variation. Production normal field packing and horizon-derived diffusivity can change live paths relative to controlled F32 fields and fixed-coefficient branches.

Ambient salt/heat conservation, density feedback, floating/settling/sediment-bound pollutants and native source-grid point accuracy are outside this bounded current comparison.

The dye figure compares all phases at the same age through 318 hours. The tail table instead compares a common calendar endpoint, when phase ages differ. Those means are deliberately different quantities.

The new diagnostic does not claim absolute continuity closure or a measured water-level derivative. Its incremental transport result is meaningful because both branches retain identical water levels. Original gate passes are preserved; the new physical diagnostic prevents production adoption.

The 335-hour follow-up includes the modeled level derivative, not an independently observed mass budget. Beyond 100 m depth the carrier represents only an upper layer, so full-domain sea-surface continuity is not a complete physical water budget. No literal level drift or missing vertical/lateral source is inferred.

## Reproduction

Canonical /srv/fdmr-compute/research/coastal-currents-20261204h. Fields results/fields-h2; observation results/radar-h2; 128 new curves results/replays-h3; 64 verified controls results/reused-controls-h3; final dye score results/replay-scores-h4.

Frozen plan, declaration qualifications, source hashes, exact core parity, all score panels, every raw dye curve and all scored radar vectors are linked below. Extract all radar archives plus analysis-and-source, then run reproduce_public.py against the extraction to independently recover all radar panels.

Retained implementation failures: inventory print syntax; field receipt key before vs actual noaa; empty tail aggregate lookup 336.0 vs 336. Corrections changed no physical state, scores, controls or gate thresholds; original versions/results remain archived.

New native runs consumed 5,223.997 CPU seconds with approximately 2.0 GiB peak under 24 CPU / 32 GiB limits in fdmr-research-hour.slice. The normal worker and GEFS stayed active. The guarded E1 research-wrapper test passes 98 native tests with exact frozen-candidate parity; five comparison-operator tests pass. E1 is not production-promoted.

The continuity follow-up uses the exact final transport source SHA-256 940d6a764282fff637de30c229816b027990918d0cfd4fcdbef36aa0fad927b0. An initial older-draft key mismatch failed before metrics; the retained corrected diagnostic completed in 1.293 CPU seconds with 187 MiB peak.

The final section-guard execution receipt initially queried the nonexistent fdmr-compute-worker.service. A subsequent check verified the actual fdmr-compute@1.service active and running, with the GEFS collection timer active and waiting. No service was stopped or started for this campaign.

## Record history

- 2026-12-04 · Prospective experiment declaration; extends the completed nearshore geometry study. Results pending.
- 2026-12-04 · Completed all declared candidate/source controls, common-support radar panels, clock sensitivities and192dye cases. Numerical consistency improves, small surface gains and spatial harms retained, broad offshore accuracy still fails simple controls. No threshold changed from outcomes.
- 2026-12-04 · After primary outcomes, the independent water-transport diagnostic exposed uncompensated incremental divergence. Decision changed from considering bounded adoption to withholding E1. All original data, gates and outcomes retained; no further full replay launched.
- 2026-12-04 · Presentation correction: restored Unicode symbols corrupted by a Windows text encoding conversion and explicitly labeled the physical verdict Withheld. No numerical result, scientific decision or historical evidence changed.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coastal-currents-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coastal-currents-20261204.json)
