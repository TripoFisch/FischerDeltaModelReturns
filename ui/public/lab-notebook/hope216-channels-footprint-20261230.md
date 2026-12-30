# Does the missed water follow closed floodplain shelves or managed boundaries?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-footprint-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Over half of later missed water lay above the gauge even using the lowest measured ground in each cell and a half-metre allowance.

## Question

Which spatial mechanism could resolve the large February and May misses without raising the river artificially?

## Method

Work on the same 26 scenes. Partition missed water and newly visible water by measured height relative to the floodplain, mapped marsh, open water and neither. Keep the original reach and external gauge level with 0.12 m and 0.50 m stress bands. Count strong optical support separately.

Within earlier and later periods compare missing optical components to the named canal, median unconditioned ground, prior observed water and features with long straight edges. Use an eight-neighbor alternative and require paired support on all 26 days. Compare the original elevation to an independently recomputed local one-metre bottom instead of hiding differences with a datum correction.

## Measured

For 1 hectare or larger patches report maximum area and dominant long straight boundaries. Summarize fraction of each miss group disagreeing with water level under both terrain summaries. Check reversing masks and a direct open-water threshold.

## Results

Among 18,514 later misses, the ten-metre median terrain stood at least half a metre above the gauge in 10,601 cells. The one-metre minimum in each cell still gave 10,521. Of the misses, 13,473 were outside the mapped wetland classes used here.

On 13 February 2023 all 7,402 missed cells exceeded the half-metre allowance by either terrain measure. Of these, 5,753 had agreement across the screened indicators. A contiguous patch included 2,130 cells and had a 370 m straight edge against observed dry ground.

On 24 May 2023 all 2,500 missed cells exceeded the allowance but just 372 survived the stronger optical check. In contrast the April 14 minimum-ground test found zero such cells among 2,445 misses.

## Physics

The elevation product contains a large flat shelf. Independent resampling of the same product cannot reveal depressions removed during survey processing. Some boundaries follow long straight segments even after excluding cloud and frame edges.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep local exposure and lateral water supply as separate hypotheses. Seek genuinely new ground shots and field histories on both sides of the straight edges. Do not raise the gauge or channel bed.

## Limitations

Bare-earth lidar may be hydroflattened and includes no historical outlet schedule. Straight edges are compatible with engineered use, sensor artifacts or the site boundary, not proof of irrigation.

The local minimum and median derive from the same survey. A straight edge does not identify a specific drain, crop or control structure. The strong optical test still uses related channels on the same sensor.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:23:13.357764+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-footprint-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-footprint-20261230.json)
