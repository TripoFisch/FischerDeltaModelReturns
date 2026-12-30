# Does removing internal map seams restore motion without walking across land?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreline-pool-replay-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Removing internal map lines restored motion in four regions. Every newly allowed step remained in mapped water. Five previously motionless Rhine walkers moved, and the second random sequence cleared two more stationary cases.

## Question

Can an exact, verified change to the ambient bank packet let particles move naturally inside their own mapped pool while protecting dry land?

## Method

Use only already approved local map and geometry files. Locate the original nine-region pool-drift point inputs by digest. If any are unavailable, report the absence and test the local source samples and mapped reference lines separately. Keep the maps, display-water membership, active reaches, diffusivity, pool proximity and all hydraulic and tracer state unchanged. No live data fetch.

Use a portable, offline difference between the raw edges and the exposed union from the registered bank filter. Keep invalid input edges and all sides of the coverage box. Verify complete source and result packet identities. Missing or stale inputs, missing validation support and malformed updates must return the original packet. Retest the registered crossings and quantify extra footprint and loading cost.

Run one hour of paired native pool walks with 60 s and 1.1 square metres per second, using the historical sequence and an independent seed. Split alternating start points. Count unsupported starts explicitly. Require no increase in stationary walkers or dry endpoints in either split of each source, no loss of accepted steps in the pooled independent sample, and a gain for Bay pools. Confirm every released path remains inside the combined mapped water whenever starting inside its valid boundary. Independently test changed geometry, wrong payload and missing update fallback. If any region fails, withhold that region. Keep the reference packet for any untested source.

## Measured

Initially dry seeds, supported seeds, dry endpoints, blocked and accepted steps and immobile walkers by map. Geometry hash checks and fallback, bundle size and browser tests.

## Results

All nine geometry archives matched their original receipts. Each sequence tested 39,974 supported starts over 2,398,440 one-minute steps. Another 4,052 Bay starts were outside the display mask. These were counted separately and excluded from the movement tests.

For the original sequence the change raised accepted steps from 2,322,174 to 2,329,250. The independent sequence rose from 2,323,489 to 2,330,444. Neither sequence had a dry endpoint from a supported start. Full lines for all 13,513 newly admitted moves were inside the reference water union.

The Bay gained 2,443 moves and 2,542 on the second run. Columbia, New York Harbor and the Rhine also gained in both splits of both sequences. The other five maps had no movement gain. No stationary walkers remained from supported starts. Results and checksums repeated exactly.

Stale, altered, unavailable and bad edits restored the original guard. Regional edits compress to about 47 kB for the Bay, 122 kB for Columbia, 125 kB for New York Harbor and 577 kB for the Rhine. Test payloads were already in memory.

## Physics

Internal tile lines have no physical basis as banks. The edited guard tests every exposed bank and island along each proposed path. Original polygon and flow connectivity, point support and diffusivity remain fixed.

## Prediction

This improves the display of pool particles only. It measures neither the accuracy of tidal mixing nor forecast skill. Unsupported Bay starting positions need a separate study.

## Decision

Select the exposed edge edit for local browser integration in the four regions with demonstrated benefits, conditional on matching both packet identities and passing bundled browser checks. Leave other regions unchanged.

## Limitations

The walker rerun is a controlled display experiment, with shared map inputs and altered random draws. It cannot establish shoreline truth or forecast performance. The map alone cannot establish wetting depth or hydraulic exchange.

## Reproduction

Follow the replay guide with the original local archive, run the historical and independent paired walks, verify all changed lines against the valid union and repeat in a fresh output directory.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Verified original point hashes and replayed the published control. Selected only regions gaining moves in both runs.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreline-pool-replay-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreline-pool-replay-20261230.json)
