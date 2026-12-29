# Salt exchange beside flowing water

These are development runs from f407f1dbcaf385bf130a9992762c0899e832f061 with earlier Sturgeon water and transport histories. The [preceding six-case protocol](../bay_island_return_20261229/reproduce.md) fixes the 43 candidate station records, comparisons and masks. The questions here concern conductivity in the water. No new hydraulic forecast, root-zone chemistry, tidal level, fish behavior or gate setting is estimated.

## Where slow water could be important

| Setting | Geometry used | What remains unknown |
|---|---|---|
| Sherman Lake | [Two satellite thresholds across reach 297](../bay_sherman_followup_20261229/README.md) suggest open ribbons of 1,560 m or 950 m within an apparent 1,900 m. | Fraction of water moving longitudinally, lateral currents and depth variation |
| Discovery Bay | [Aerial, levee and path evidence](../bay_montezuma_20261229/discovery-route.md) distinguishes Willow Lake and the rear of the western residential arm. The model pool connects at node 197. | Correspondence between mapped area and stored volume, pumps and hidden connections |
| Grant Line | The [operator and field review](../bay_grant_followup_20261229/operations.md) distinguishes side storage in Doughty Cut from arterial flow through the western sensor. The mapped conductivity attachments are channels 205 at Doughty, 206 at Grant Line East and 213 at Grant Line Canal. | Side storage geometry, actual flap timing and forebay intake hours |

Visible width and surface area are proxies. No ditch or gate is added. The earlier two-gauge Discovery calibration is not used. The control has the original full channel and pool volumes. Each arm moves some of that same water to a parallel, stationary compartment. At launch the compartment receives its own local mobile concentration, and the model keeps this salt on its inventory.

## How it works

Reserve a constant volume S at each selected location. Deduct it once from the active flow volume at all times. All existing changes in water volume and all fluxes stay intact. Channel sites use equal-volume transport cells per reach. The margin has a separate concentration per cell. Every 300 seconds, the original advection and dispersion calculation runs on the active part of the water, then exchanges scalar with the side compartment. The callback uses the analysis hook only for timing. No measurements or net mass enter there.

For mobile amount M, mobile concentration x and side concentration y, let E be the equal volume passing each way during the step. At constant end-of-step volumes the exact mass transferred into the moving water is

    (y − x) × (1 − exp(−E × (1/M + 1/S))) / (1/M + 1/S).

The other compartment loses the identical amount. Transfer is zero at E = 0 and approaches complete mixing as E increases. Exchange through the local tidal prism sets E to the absolute change in stored water over the step. A slower test uses S × 300 / 90,000 instead. E is a rate integral for a two-way exchange, not a withdrawal of additional water. Neither the mobile compartment nor the side water can become more concentrated than both were at the start of this exchange. This is exact for the local pair. Its timing relative to longitudinal transport is approximate, and reducing active volume can change the native solver's number of internal steps.

- [Sherman](sherman-plan.md) uses wide and narrow to exchange the slow fraction at the two estimated widths. Ribbon isolates the narrow ribbon's margin.
- [Discovery](discovery-plan.md) uses willow for a permanently separate lake, fingers for a second exchanging compartment behind the western arm and blind for an isolated second compartment. Results list mean concentration in the active water and the volume-weighted concentration of the whole pool. Neither is a gauge score for an individual finger.
- [Grant](grant-plan.md) uses cut and half for reserves equal to the prior 25-hour storage range and half that range. Pocket isolates the full range. The Doughty readings sample the mobile cells. A measurement right by the bank could instead see partly stored water.
- [Combined](combined-plan.md) uses network for narrow, fingers and cut together, sealed for the corresponding isolated cases and day for exchange over 25 hours. Willow stays isolated.

## Reading the tables

The unchanged [comparison procedure](../bay_drain_history_20261229/review.py) uses only previously released development support. Five starts cover 336 hours. The November 19 start covers 332 hours. The October 18 paired comparison was already public. No newly reserved dates are opened. These are reconstructed water histories with some information only available later. The original analysis does not use the eight withheld stations. Repeated tides and nearby gauges are correlated. Tiny differences between runs are not evidence of a statistically resolved gain.

Each entry in the [station ledger](exchange-records.json) contains matched errors in µS/cm, numbers of readings, prior signed bias, mean signed change in modeled concentration, and the last-reading error where available. Each eligible station and launch has equal weight. A lead window needs 24 matched readings. In the [regional table](exchange-summary.json), the aligned comparison's hold field denotes DSM2 QUAL. Elsewhere it is the earlier gauge reading. The table includes each loss over 5% across seven windows. Windows overlap. A field comparison unavailable at one start contributes no win or loss there. The [response ledger](response.json) gives the reserved volumes, changes in pool concentrations, signed error changes at each start and interaction at individual stations. It subtracts component responses from the combined mean concentration shift, with no assumption that RMS errors add.

## Reproduction

Use a writable copy in the same relative layout as this study. Python 3.11 or newer with assertions enabled can rebuild the tables and check all code, input and result digests in [receipts](receipts.json) using the private-input-free command below. Set VAL to the absolute tools/validation folder if using a separate scratch directory.

~~~sh
python -B recheck.py --public
~~~

For exact transport histories, use the trusted private histories, native runtime and environment from the [source study](../bay_supply_origin_20261229/reproduce.md) in a dedicated writable scratch copy. The original raw histories do not ship with these receipts. Keep each worker to one thread and check that PYTHONPATH includes the earlier study helpers. Do not load arbitrary input caches.

~~~sh
export PYTHONPATH="$VAL/bay_drain_history_20261229:$VAL/bay_supply_origin_20261229:$PYTHONPATH"
for c in nov02 nov19 oct03 oct18 sep03 aug19
do
    python -B trial.py "$c"
done
python -B recheck.py --assemble
python -B recheck.py --public
~~~

The first pilot repeated the original November 2 station series exactly, then stopped because a reporting array had reused the pool index variable. The repeat used distinct variables and rechecked the full control before running any candidates.

A worker wall-time limit interrupted the sequence before the last candidates finished. The remaining arms restarted from the same original launch snapshots. Each arm has a separate output and the verification requires the complete set, all timestamps, original water/observation identities and unchanged controls.

The first receipt compilation computed the station scores, then failed while forming a relative path through two parent directories. The repeat canonicalized the paths to the validation folder, rebuilt the same scores and passed the public digest check. The six unchanged control arrays were byte-identical to the original transport histories. Across all 78 records the budget check against starting inventory passed the one-part-per-million test. No parameter was selected from receiving-station errors.
