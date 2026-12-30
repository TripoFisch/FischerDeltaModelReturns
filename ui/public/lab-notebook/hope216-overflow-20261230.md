# Should the marginal cells yield to measured high-flow geometry?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-overflow-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Using different rules for ordinary and flood flows helps, but the measured channel surveys switch too late.

## Question

Can a different treatment of low water and flood water retain the spatial gains without hurting broad flows?

## Method

Use the preceding threshold maps for land class and distance together and the neutral 300 m blocks. Include two sides only and a static-polygon low-flow control. Keep the unmodified route on all high-flow dates above the already defined 100 cubic metres per second. Do not retune the split. Independently estimate onset in the two other winters from the lowest field discharge with a parallel measured overflow, and from the lowest discharge with measured maximum width at least half the median reachable cross section. Use those alternatives without clamping. Add a stage-only control triggered by the lowest training stage with a measured parallel flow. If no training support, do not classify the missing arm.

Keep the unmodified outside area and the twenty fixed dates. Require paired comparisons by year and both optical rules. Report raw false wet and false dry counts. Count dates and sensitivity to the strongest single gain. Compare against original, always-static, and the hybrid using static mapped water on low flows only. Preserve both the largest gain and largest loss. A threshold inferred from measured branches may correspond to separated channel measurements at distinct offsets.

## Measured

Require improvements on 2017 and 2023 against all three controls using both labels, no 2019 loss against unmodified, no increase in high-flow errors, and a pooled gain after removing the single most favourable date. Require the physical onset versions to agree before carrying any method forward.

## Results

At the pre-existing 100 cubic metre per second diagnostic cutoff, the 300 m grouping cut total errors from 24,479 to 17,135 and the alternate optical errors from 24,259 to 17,698. The combined land and distance rule gave 18,093 and 18,946 respectively. Both passed the diagnostic checks.

On 2023 primary labels the 300 m partition missed 12,205 of 78,018 visible pixels, against 17,068 for unaltered routing and 15,434 for static water. Across all 20 dates the grouped partition improved six and hurt two. Removing its best date still leaves 4,918 fewer errors. On 22 January 2023 it introduced a net 1,175 errors.

The lowest observed parallel discharges and broad widths gave the same switches near 524 or 784 cubic metres per second. The stage-only switch selected the same dates. At those switches the 300 m high-flow errors rose from 2,254 to 3,322 and the combined classes rose to 3,857. Neither met the physical condition.

## Physics

Standing water can spread over fields before the broad-flow surveys encounter a second moving channel. The measured occurrence of overflow can follow the onset of inundation.

## Prediction

The 2023 thresholds use earlier winters, but the same years prompted this diagnostic. The low-water masks are statistical placement tests. No measured water balance or prospective forecast was supplied.

## Decision

Keep the contrast as an experimental result. Seek measurements in the gap between ordinary flow and the first broad survey before changing a hydraulic rule.

## Limitations

Previous low and high errors prompted this test. These open years cannot establish independent forecast skill. The control at 100 cubic metres per second is a diagnostic bound rather than a measured hydraulic transition. No stage or volume is changed.

The diagnostic cutoff is inherited from earlier checks. The field measurements are sparse and may share offsets and dates. The nominally separate physical alternatives therefore provide little independent evidence.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_step_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:23:26.083386+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:25:27.611320+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-overflow-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-overflow-20261230.json)
