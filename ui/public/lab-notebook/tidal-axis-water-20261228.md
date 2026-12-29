# Can surveyed path lengths reduce excess tidal motion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-axis-water-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Mapped path lengths reduced local errors and made the September Bacon Island error 39% worse.

## Question

Does using the full bend length in the Threemile and Rio Vista reaches improve their current reversals and conductivity without damaging surrounding water?

## Method

Control is the six frozen Sturgeon runs. Repeat each expanded Saint-Venant solve using projected centerline arc lengths of 309, 310, 430 and 431 in the pinned geometry. Keep sections, roughness, forcing, gate rules and the rest of the network. Change both storage and along-channel resistance through length, never scale a flow after solving. Preserve channel fraction at all fixed sampling points, transfer the original warm inventory conservatively, redo the seven-day initialization and use identical station support. Score 15-minute USGS 00060 against signed local flow at projected station fractions. Linearly interpolate the step means to target times at step midpoints. Match like-direction crossings once within three hours with two signed readings each side. Test both other river flow records as guards. Compare flow amplitude, timing and salt on each date.

## Measured

Water changes by design. Keep all external forcing fixed. Require smaller median absolute reversal error at Rio Vista, lower median Threemile M2 amplitude error, no median reversal loss beyond one 15-minute sample at any of the four flow sites, and no date with over 5% worse discharge RMSE. Both focus salinity gauges must improve in a majority of available cases and protect all seven bands. Require the same inputs and clocks, finite nonnegative tracer and a relative budget residual below one part per million. Score all 43 sites including the eight excluded gauges at matched quarter hours with at least 24 readings. Report RMSE, MAE and bias on the full run, weeks and shorter bands from the earlier study including day 14. Holding uses a reading within six hours of issue. Reject any change with a supported RMSE loss over 5% on any of the seven bands, fewer wins against holding in a band on all or excluded gauges, or worse mean or median paired percentage RMSE across all or excluded sites on full or week two. Do not tune on outcomes. Check joint effects separately before retention.

## Results

Six rebuilt water solutions cut median Threemile amplitude error from 249.6 to 181.1 cubic metres per second. Rio Vista reversal error shifted from 27.58 to 27.19 minutes.

Median local conductivity RMSE fell 17.1% at Threemile and 5.4% at Rio Vista. Whole-network average change was 0.28% worse. Wins over holding fell from 95 to 93 of 231.

## Physics

Changing distance alters both storage and resistance.

## Prediction

Remote losses outweigh local improvements under the registered rule.

## Decision

Reject this combined geometry. Isolate the two reaches.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.

A map line does not establish hydraulic length or the correct section area.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Reject this combined geometry. Isolate the two reaches.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-axis-water-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-axis-water-20261228.json)
