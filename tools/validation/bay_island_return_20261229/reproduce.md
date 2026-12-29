# Upper Jones return-water experiments

The prior [drainage analysis](../bay_drain_history_20261229/reproduce.md) found that drainage could explain much of the modeled downstream conductivity response. This study asks which specific connection matters, whether the pump evidence supports a correction, how well that historical evidence transfers, and how long the earlier discharge lasts. [Survey notes](survey.md) distinguish the two map locations, the ordinary pumping station and emergency dewatering.

## What was held fixed

The source for these development tests is 6309a0b3d07a467502d90a16276b7fcfcb024f0d. They use the same protected data boundaries and original measurement masks as the [source study](../bay_supply_origin_20261229/reproduce.md). No new holdout was opened. The August 19, September 3, October 3, October 18 and November 2 starts in 2026 cover 336 hours each from 08 UTC. The November 19 start runs 332 hours from 12 UTC through December 3 at 08 UTC. Only the already published aligned comparator support is reused, including October 18. These conditional histories use reconstructed forcing. They do not score an issued forecast.

Sturgeon's native conductivity solver uses the archived channel water, external flows and stage inputs with the same guarded starting inventory. Each of six unchanged controls must reproduce every original station concentration exactly. The solver takes 300-second steps. The comparison uses quarter hours. Each station and initialization period with at least 24 observed samples contributes equally to the reported mean of root mean square errors. Eight sites did not update the starting condition. Seven overlapping forecast windows are retained. The full period comparisons cover 233 site and start pairs at 43 candidate sites, 231 with the last observation as an additional reference. Reconstructed DSM2 QUAL comparisons retain only 21 aligned pairs across seven stations and three starts. The displaced Emmaton comparison stays excluded. The reference in each aligned record is QUAL even where a generic column is called hold. A deterioration greater than 5% at any scored site or lead is a veto. A gain of any size counts for strict head-to-head wins. Small changes cannot be resolved confidently against field uncertainty.

OBI measures Old River at Bacon Island, MDM measures Middle River and GLC and GLE are Grant Line Canal and its eastern station. DGL is Doughty Cut above Grant Line. VCU is Victoria Canal and TPP is Tom Paine Slough. Discovery Bay has an additional simulated pool mean at each reporting time. Neither a point reading in its blind fingers nor a reading at its mouth is assumed to equal the pool. The published [two-entrance survey](../bay_montezuma_20261229/discovery-route.md) explains this distinction.

## Test families

- The source removals named first and second refer to nodes 115 and 121. Both means removing their concentrations together. The water still enters. The summation residual measures departures from additivity in separate, nonlinear transport runs.
- Historical controls use 1985–2003. Each historical pump record is paired with its closest unambiguous assigned model node within 500 m. Require a distance margin over 100 m if there is a second node. Exclude shared mapped nodes and those where the prior area check implies under 95% maximum ownership. Require at least 10 measured days and four distinct years. A large upper area bound is necessary but cannot certify a sole contributing owner.
- Center uses the median of annual medians at that outlet. Envelope clips only values outside the historical daily range. Paired limits the change to multi-outlet areas where a second active outlet lies within the first outlet's historical range. There is no transfer of a concentration record from an unsupported pump.
- Shared gives both active outlets within the same area their common flow-weighted concentration. Guard uses that calculation only during a corroborated range discrepancy. Minimal uses the smallest fraction of that same mixing needed to reach the historical interval, stopping at full sharing if necessary. One fraction is applied to all active ports of the island. All three preserve scalar load within that island at every step. Conductivity times water volume is a salt proxy, with no claim that all dissolved species behave identically.
- The rolling year test at pump outlets gives older observations the opportunity to predict later years. The training cutoff is January 1 of the year being predicted. No held-year sample updates the calculation, even if multiple observations occur during that year. The seasonal estimate uses the target month and its neighbors. Revert to the annual estimate where fewer than ten sampling dates or four years support the narrower window. Later readings outside historical limits are counted explicitly. Within-site and within-year dependence limits the interpretation of a sample count.
- The earlier pulses are carried on the actual stored water. Release the requested labels only in the seven days ending at launch. Water is a unit concentration. EC is the earlier prescribed conductivity itself. Excess is just the excess above documented range where supported. The tracer starts at zero. No pulse is added to an assimilated operational restart. These model exposures should not be summed with each other or with observed water quality. The pulse receipt counts all available model times and isolates the modeled effect without an observational availability mask. The acceptance threshold for relative mass discrepancy is one part in a million, with no negative or nonfinite samples allowed.

## Two alternative transfers and an earlier storage test

When the two inputs differ greatly, complete sharing can still leave both outlets above the historical range. The three sharing rules might then return identical concentrations. Two other comparisons keep the same source load, with either the documented area-weighted distribution or a transfer stopped at the sibling's remaining historical headroom. The area allocation is restricted to convex mixtures of the original concentrations to avoid creating extreme concentrations at small flows. The sibling's capacity uses the range at the better documented outlet of the same island as a stress limit. It is not a measured second range.

The contact-store test uses the regional lowland available water fraction and rooting depth from land.toml with the land areas in land_units.json. The water volume is fixed. In a step with throughflow volume V and store S, the difference between store and incoming concentration decays by exp(−V/S). Outgoing concentration is calculated from the exact integrated balance. The three initial concentration estimates are the first active combined model input or its area-weighted fallback, that concentration projected into the supported historical interval, and the historical center. Initialize on the seven-day prelaunch clock. Keep the channel restart unchanged so only the future incoming chemistry differs. Water and exported plus retained scalar are conserved. The modeled source series may already contain a storage delay. Treat this extra mixing as a limiting experiment.

An assertion caught four surplus warmup hours on the November 19 run. Its history is 7 days and 4 hours long, so the study uses precisely the final 7 days ending at issue. This is identical to the full warmup elsewhere. A tiny negative value in the October 18 unscaled conductivity pulse triggers the strict positivity veto. The units test uses the same input sequence after changing the internal units, with timestamp and output hash checks. It cannot restore October 18 to the original comparison.

## Reproducing public results

From a clean writable copy of this study in its original source layout, use Python 3.11 or later, assertions enabled. The command rebuilds the field tests and summaries from compact records, checks unchanged masks, original input identities and budgets, and checks their hashes. It needs only the standard library and the cited earlier repository files. It does not fetch any data or run the private model.

~~~sh
python -B verify.py --public pulses units
~~~

## Repeating the native runs

Use the trusted original source study environment and its read-only development histories. In a dedicated writable copy of just the scripts, set RESEARCH to the root of the run, with input/extract.zip from the original model. VAL is the absolute tools/validation folder. Keep the original environment settings for the prior study and use one thread per worker. The public imagery endpoint may change. The photo metadata records the requests, not a dependency of the numerical runs.

~~~sh
export PYTHONPATH="$VAL/bay_drain_history_20261229:$VAL/bay_supply_origin_20261229:$PYTHONPATH"
python -B pump.py
python -B variants.py
for c in nov02 oct03 sep03 oct18 nov19 aug19
do
    python -B island.py "$c" control first second both
    python -B island.py "$c" center envelope paired shared guard minimal
    python -B island.py "$c" area capacity store bounded observed
    python -B earlier.py "$c"
done
python -B units.py
python -B verify.py --assemble pulses units
python -B verify.py --public pulses units
~~~

Reuse the stored aerial receipt for numerical reproduction. Run aerial.py separately if fresh public imagery is desired. A changed receipt must remain separate from the frozen original. The observation files contain project-supplied historical field records. No raw model files, station series, or retrieved imagery were added to this study.
