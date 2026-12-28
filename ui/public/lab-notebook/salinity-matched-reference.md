# Matching raw DSM2 QUAL and auditing Martinezâ€“Emmaton observations

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-matched-reference.html) · Delta salinity · 2026-12-04 · completed

The recovered QUAL control is compatible. Our transport is close to raw DSM2 QUAL but has not surpassed it broadly; simple recent-observation controls win several cases. Existing Martinez filtering reconstructs all 671 compared October hourly values on common support. November retains 57 unexplained hours. Emmaton is the correct station, while depth and cross-section representation and excess tidal amplitude remain unresolved.

## Question

How does raw DSM2 QUAL compare with our transport on archived and own water, and can independently documented sensor or output conventions explain the remaining regional discrepancies?

## Method

Freeze the same four reused windows and eight stations before reading new comparison scores.

Verify recovered QUAL identity, resolved run echoes, portable input closure, channel locations, timestamps, EC units and DSS status before interpreting a matched model comparison.

Use separate model-only and causal-baseline panels with identical station/time masks within each panel. Baselines use only pre-origin observations: the latest value, preceding 25-hour mean and repeated previous 24 hours.

Recover primary Martinez and Emmaton readings and metadata. Audit observation operators before introducing storage or mixing parameters. No blanket boundary scaling is proposed.

## Measured

All station, day and regional errors and harms; mean bias, centered error, daily mean errors and fixed semidiurnal amplitude/timing diagnostics.

DSS and input compatibility, exact shared support, sensor depth/unit/time/quality evidence, frozen-versus-primary ingestion differences and unresolved metadata.

## Results

Compatibility passed: 21 scalars, 376 node and one reservoir concentration rows, 179 output rows, 55 HYDRO datasets with only documented operating-rule path relocation, eight output placements and identical aliases, and valid instantaneous 15-minute DSS records. This supports comparison with this particular raw QUAL run, not a universal DSM2 benchmark.

On model-only shared masks, daily-mean MAE for raw QUAL / our transport on HYDRO / our own-water path was 815.651 / 827.395 / 827.922 uS/cm on October 3; 583.687 / 590.360 / 591.128 on October 18; 600.738 / 609.992 / 610.151 on November 2; and 529.647 / 526.888 / 523.133 in the storm. Our own-water path improves eight of 32 station-event MAEs and worsens 24; relative aggregate error is worse in all four cases. Every station and daily harm is retained in the linked results.

On the separate common-mask baseline panel, the preceding 25-hour mean and repeated prior day beat our own-water aggregate daily error in the first three windows but lose in the storm. Persistence wins the first two and loses the last two. These controls have pre-origin target observations; the free models have known future forcing. Their information differs and this is not as-issued forecast validation.

Raw QUAL retains the large low Port Chicago mean, roughly -2,180 to -2,908 uS/cm. At Emmaton both paths oscillate too strongly and early, but our published output path has a larger discrepancy: raw QUAL M2-like amplitude ratios are 1.82–2.28 versus 2.27–2.86 on our own-water path. Raw QUAL centered RMSE is lower in all four cases. The fitted oscillation is descriptive, not a uniquely identified travel time.

Primary hourly Martinez and Emmaton readings equal their event readings at the same hour on every common timestamp; they are not preceding-hour averages. Frozen Emmaton scoring observations equal fresh sensor 100 event data exactly at 1,344 / 1,343 / 1,344 / 1,344 common times. The scoring observations remain unchanged.

Martinez frozen hourly inputs differ from current primary readings at 66 / 55 / 38 / 40 compared hours, with RMSE of 1,026 / 862 / 738 / 694 uS/cm. Reapplying the actual hourly 500 uS/cm isolated-neighbor filter and existing gap fill reconstructs all 671 compared October hourly stamps on common support (336 + 335) within 0.00334 uS/cm. All rejected points have blank flags, which is not QA approval. Of the October hourly rejects, 48 of 66 and 42 of 55 survive the same threshold at 15-minute resolution. November still has 34 and 23 unexplained residual hours; the original global-store and revision history is unavailable. No filter was disabled and no new intervention skill is claimed.

Martinez bottom sensor 102 is listed as active but has zero valid nonnegative readings across the retrieved interval. Emmaton bottom readings exist and differ materially from standard readings; labels alone do not justify a vertical average. Current Emmaton coordinates are about 4.6 m from DWR’s station point under the stated datum assumption. Both solvers use the same 4,177-foot channel-end output; its nearest drawn centreline endpoint is about 133.6 m from the station point. This is a schematic geometry offset, not a proven cross-bank displacement or gross wrong-station identity. Depth and cross-section representation remain open.

An independent arithmetic audit rebuilt 288 station/branch/panel rows, 4,014 accepted daily branch rows and 13,564 numeric checks with zero discrepancies. Model-only support totals 10,661 / 10,646 / 10,629 / 10,519 samples; separate baseline masks retain 10,596 / 10,512 / 10,203 / 10,492. Each branch has the same 112 / 112 / 112 / 110 accepted station-days within its panel, including two Bacon Island storm-day exclusions.

## Physics

The compatible raw QUAL control and primary-data audit improve diagnosis, not production physics. Common source, history and geometry errors persist, and our published output path has an additional Emmaton amplitude discrepancy; transport dynamics and endpoint sampling have not yet been separated. October processing identity on common support is strong evidence of filtering effects, not proof that every removed measurement is physically valid. EC-volume remains a proxy, not kilograms of salt.

## Prediction

Broad superiority is not demonstrated. Our own-water path has only a small absolute aggregate storm advantage and loses 24 of 32 station-event comparisons with raw QUAL. Strong simple controls expose substantial room for better initialization and forcing treatment. These reused known-forcing cases do not establish operational 14-day forecast skill.

## Decision

Next declare a separate Martinez quality-control comparison with duration-aware evidence, preserved flags and hard missing/range checks, explicit incoming EC-volume changes and all regional harms; retain November’s 57 unresolved hours. Separately investigate the additional Emmaton published-output amplitude error with fixed inputs and numerical controls before adding storage or layers or fitting dispersion. Expand targeted initialization only with genuinely untouched or prospective cases. No production or deployment change was made.

## Limitations

December 4 follow-up qualification: primary DSM2 code shows downstream channel output is the last channel parcel, while our endpoint output is the mixed junction. The unchanged scores compare published paths, but matching channel/distance is not a matched observation operator. The extra Emmaton amplitude error cannot all be assigned to transport numerics; the separately declared Emmaton experiment tests this distinction without moving observations or changing state.

All four windows are reused, including the historically named reserved_oct18 case. Observations are latest-revised and forcing is known; causal controls do not prove as-issued availability.

The own-water path also differs in geometry, state transfer and recent history. The shared archived-HYDRO comparison changes transport implementation and endpoint sampling, while the own-water comparison also changes hydraulics. Neither isolates numerical transport error on its own.

Model-only and baseline panels use different common masks. Cross-panel scores must not be treated as paired comparisons. Raw tidal diagnostics and daily-mean errors measure different things.

All retrieved CDEC flags are blank, not independently QA-approved. Active Martinez bottom metadata supplies no valid bottom readings. Historical CEMP depths do not verify the 2026 configuration and do not apply automatically to USBR-operated Emmaton.

Emmaton sensor depth, cross-sectional representation and exact horizontal datum remain uncertain. No score-selected clock shift, boundary multiplier, location adjustment or top/bottom averaging was adopted.

## Reproduction

Immutable source archive SHA256: 64b86ed253ef9ea31e89b3813ffbffa967e1c3521cc92ad60744a889790c702d. Matched declaration signature: fff3440d974694f4d67fad2ae58274a6bbd4050ad678043d2d6e19f87caebe30. Source and original input closure remain on compute; linked receipts preserve all hashes.

Matched extraction and scoring used 6.371 CPU seconds and a reported 94.3M memory peak; primary diagnostics used 0.479 CPU seconds and 64.4M. Both jobs were limited to one CPU and 8 GiB. The worker and GEFS timer were active afterward. Six focused actual-native tests and nine local postprocessor tests passed; Ruff F/E9 passed.

The evidence archive contains exact matched arrays and masks, primary raw responses and source manifests, DWR geometry and independent arithmetic code. The later processing attribution is explicitly exploratory and ran pure Python functions only; no new forecast replay was run.

## Record history

- 2026-12-04 · Follow-up source inspection found different QUAL parcel and our mixed-junction endpoint operators. Added an explicit qualification and evidence link; prior scores, raw arrays and masks remain preserved; present-tense causal wording is corrected because full error attribution to numerical transport is no longer justified.
- 2026-12-04 · Notebook and plan opened during preparation before new raw QUAL scores or primary-observation comparisons.
- 2026-12-04 · Matched compatibility and scores completed, followed by primary-data and physical-placement audits. Filtering reconstruction was added as explicitly exploratory processing attribution after the raw-data discrepancy appeared. All harms and unresolved hours retained; no new model intervention or deployment.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-matched-reference.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-matched-reference.json)
