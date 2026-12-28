# Matched coastal currents: more observations, simple controls still win

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coastal-current-contest-20261205.html) · Bay and coastal interfaces · 2026-12-05 · completed

Restored radar fills eight missing historical hours, but the existing coastal surface-current carrier still loses to zero current and observed 24-hour persistence on matched support. The near-Gate gap was an ownership mask, not absent radar: all 17,755 near-Gate vectors belong to the Bay mesh. No new physical candidate or forecast gain is claimed.

## Question

What do the unchanged coastal carrier, raw remapped WCOFS and strong simple controls achieve on identical radar support, and does restored observation ingestion change that assessment?

## Method

Freeze source, geometry, original observation-pair and result hashes before new acquisition or candidate scores. Reproduce the previously exposed November 21 through December 5 control panels, including every regional/block harm and both stricter time and persistence masks.

Use the original physical radar coordinates and containing triangles on the exact serialized coastal geometry. All branches share time, wet support and finite masks. Surface 2 m is primary; source top-level and transported-depth panels remain separate diagnostics.

Acquire the complete configured 384-hour coast request through the restored NDBC provider using a fresh provider-specific cache. Preserve every raw response, quality array, request and freshness receipt. Never merge provider histories or select a quality threshold after seeing scores.

Compare the restored provider on the same frozen model window, retaining separate observation cohorts. Construct exact prior-day persistence on the full observation clock before cropping to model hours. Report new observations after the model cutoff as coverage only.

Keep instantaneous primary and fixed centered-hour/preceding-hour sensitivities on identical adjacent-supported masks. No model parameter or timing convention is fitted to radar.

After recognizing the coastal ownership limitation, independently count raw near-Gate observations before either mesh mask and then classify the same points against actual Bay and coastal geometries. Do not infer missing measurements from zero pairs in one ownership panel.

## Measured

Vector RMSE, east/north bias, speed bias and MAE, complex-correlation magnitude and angle, direction error, per-cell temporal-anomaly correlation, and exact paired cells/hours for every retained region and time block.

Original-control scalar parity, provider vector/mask continuity, acquisition freshness and historical coverage, independent Bay/coast ownership counts, and offline public-evidence reproduction.

## Results

All 16,848 original control/support scalars reproduce, with maximum difference 2.84e-14. Original primary support is exactly 258,016 pairs across 328 hours; persistence-common support is exactly 182,723 pairs.

Restored observations add eight missing hours and 6,415 pairs: 264,431 pairs across 336 hours and 1,507 observed coastal cells. On overlapping hours, masks are identical and maximum vector difference is only 8.43e-8 m/s. These are separate provider cohorts, not a merged cache or new independent event.

On restored all-model support, top-2-m vector RMSE is 0.247620 m/s for raw remapped WCOFS, 0.246783 for the existing corrected carrier, and 0.231297 for zero. The current carrier is about 6.7% worse than zero despite a small improvement over the raw remapped source.

On the separate 195,571-pair persistence-common support, existing-carrier RMSE is 0.233486 m/s, zero is 0.217901 and exact observed 24-hour repeat is 0.207869. The existing carrier is about 12.3% worse than persistence. Scores from these different supports are not interchangeable.

Regional harms remain visible. During the final two days, the existing carrier beats zero in aggregate (0.209931 versus 0.245489 m/s) but is substantially worse near Pacifica/Half Moon Bay (0.229146 versus 0.165570). On common adjacent support, centered versus instantaneous versus preceding-hour RMSE is 0.233596, 0.234634 and 0.235737; a clock change does not explain the main gap.

The fresh production-path request returns 382 consecutive hours and 380,569 finite vectors through December 5 20 UTC. The latest finite vector is 2.41 hours old; two unavailable terminal requested hours are explicit. The 21 hours after the frozen model cutoff are coverage evidence only.

The near-Gate geographic box contains 17,755 raw finite vectors across 59 locations and all 336 hours. Every observed point lies inside the Bay-owned geometry. The coastal mesh contains zero grid locations in that box. The coast-only panel therefore says nothing about near-Gate current skill; it is not a radar outage.

A 33.37 MB public bundle retains every scored sample, separate observation masks, all 16 raw radar replies and normalized arrays. Offline reproduction verifies 80 payload hashes and all 33,696 score/support scalars, with maximum difference approximately 2.84e-14 in the root rerun. An independent direct-arithmetic review checks 18,720 values within 5.55e-17; correlations and directions are explicitly outside that independent subset.

## Physics

This study improves validation coverage and identifies an ownership omission; it does not modify the physical engine. Separate interval-budget work shows why the existing coastal correction needs repair. A new correction must pass its physical gates before observational scoring, and neither improved ingestion nor faster dye export is proof of better physics.

## Prediction

The existing retrospective current fields do not beat zero or persistence over the full matched window. No new candidate, independent chronological event or as-issued forecast is evaluated here. Radar approximately samples the upper metre; model 2 m, top-level and depth-mean operators differ, and WCOFS can assimilate related radar data.

## Decision

Retain the restored observation path and permanent matched controls. Repair coastal conservation before admitting a new candidate, and separately test Bay-owned nearshore currents where the near-Gate observations and most retained dye actually reside. Do not publish coastal-only absence as absent radar or as a full-system validation result.

## Limitations

All dates and most model outcomes were previously exposed. Inherited labels B4_held and B5_held are historical identifiers, not new independent holdouts.

The current-source arrays are remapped/coarsened retained fields, not native-grid truth. The same observation/model support is required for every comparison; the persistence panel has a different, explicitly smaller mask.

The coast-only mesh excludes the near-Gate region. A separate Bay-owned evaluation is required; no near-Gate skill or local flushing accuracy is inferred here.

No later complete transformed source/issue archive is established in the checked frozen inventory. Raw forecast filenames alone do not prove every input was available at forecast issue time.

HDOP and site/radial counts are retained but do not constitute full QARTOD certification. Temporal averaging and depth mismatch remain interpretation limits.

The first restored persistence calculation unnecessarily cropped away available prior-day observations. Its source, results and logs are preserved as controls-n1; corrected controls-n2 uses the full radar clock before cropping. Primary raw/control/zero scores and original-control parity were unaffected.

The public package reproduces radar parsing and score arithmetic without the original large fields. It does not rerun model transformations or establish forecasting independence.

## Reproduction

Download current manifest.json and all six matched-evidence-01.tar.gz through matched-evidence-06.tar.gz files. Extract all archives into one empty directory and copy manifest.json into that directory. With Python 3.11 or newer, NumPy and SciPy, run python source/tools/validation/coastal_current_contest/reproduce.py . from that directory. No network or native model is required.

The compact layout stores one full-precision current vector per scored location/time and distinct old/new observations and masks. Every contributing knot needed by the declared time means is retained. All raw provider responses and quality fields remain intact.

prior-full-bundle-manifest.json identifies the superseded 186 MB package retained on compute. Its old archive names are provenance records, not additional files required for the compact reproduction.

Read near-gate-ownership.json alongside all zero-support panels. The exact executed ownership-source.txt is downloadable; the limited issue-inventory.json distinguishes valid-time cache files from an established issue-time forecast archive.

## Record history

- 2026-12-05 · Completed original-control parity, fresh configured radar acquisition, separate restored-provider comparison and independent offline checks. Preserved the corrected persistence-support attempt. Explicitly distinguished zero coastal ownership from actual near-Gate radar availability; queued a separately declared Bay-owned comparison.
- 2026-12-06 · Editorial cross-reference: the README now distinguishes the retained earlier unresolved cubic construction from the separately frozen canonical candidate. The later candidate passes physical construction but fails both late aggregate radar screens; see coastal-candidate-current-contest-20261206. Original results and verdicts here are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coastal-current-contest-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coastal-current-contest-20261205.json)
