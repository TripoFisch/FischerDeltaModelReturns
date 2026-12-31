# Does the Clifton Court signal repeat through summer and fall?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-banks-seasons-20261231.html) · Canal transport · 2026-12-31 · completed

The early win at Banks did not hold across six previous starts. Forebay water raised conductance error in every period. Temperature improved on average but won only two starts.

## Question

Does the Banks forebay improve conductance and temperature consistently as season and pumping change? Is the interpretation robust to travel time and measurement position?

## Method

Use the common historical Sturgeon water cases from 19 August, 3 September, 3 October, 18 October, 2 November and 19 November 2026 in the established transport and thermal archives. September 18 lacks an accompanying salt archive in this set. Check hashes of trusted inputs before loading them, check the time series and donor identities, and compare water histories. Report any differences. The two constituent results cannot count as joint evidence from one hydraulic history if the applied pumping or clocks disagree.

Retain the archived initialization and unedited upstream inputs for each constituent. Verify that HBP itself is absent from the conditioning data. Extract the Sturgeon pool and the identical connected-channel donors used by the guard, at 15-minute intervals. Convert pumping to cubic metres per second using the relevant original units. Apply the same modeled volumes and travel times to both donors. Keep the existing primary segment at 55 m from HBP, the adjacent 493 m segment as a sensitivity. Suppress unsupported departures before a known state. Do not bridge volume deficits by extrapolation.

Seal predictions and source hashes before retrieving these HBP readings. Compare each hour after each archived issue through the earlier of its last available native sample and 336 hours. Retain shortened or missing support. Use the earlier CDEC checks, exact station coordinates, quality flags, hour matching, local spike sensitivity and minimum daily size of 18 pairs. Score RMS, signed bias and median absolute error on identical pairs per quantity and date. Include reference controls only if they supply independent comparable fields at the same route. Do not mix the historical starts with the sealed 31 December forecast.

Require at least four eligible starts with at least 80 percent coverage per quantity, at least one in August or September and one in October or November. Require lower combined RMS and absolute bias separately for each quantity, with a majority of eligible starts and daily blocks improved for each, and aggregate gains in both seasonal groups. Repeat at the second eligible segment. Report each miss and any loss of support. Historical reconstructions cannot replace prospective verification.

## Measured

Matched hourly observations and modeled conductance and temperature at HBP across six prior starts. Water source, time and location identity, transported volume, error, bias and day support.

## Results

Registered after the December reconstruction and inspection of available filenames, metadata and prior study designs. No HBP result from these six periods was examined.

All six runs matched the pump time series and gate junction. Five thermal histories had an extra McCormack-Williamson reservoir. The November 19 run matched the complete tested water fields. All salt and temperature budgets closed within 3.7 parts per billion of the recorded scale.

At the primary Banks segment, 1,948 of 2,012 eligible-clock hours yielded paired measurements. The explicit pool increased conductance RMS from 111.61 to 129.42 µS/cm, losing every start. Signed bias grew from +71.62 to +87.76. Summer fell short at 61.55 against 55.91, and fall at 153.24 against 131.54. Only 8 of 82 daily blocks improved.

Temperature RMS fell from 1.965 to 1.951 °C but only 2 of 6 starts and 33 of 82 daily blocks improved. The pool was worse in summer. The second eligible segment agreed on both decisions over 1,945 hours. No local spike flag removed any matched reading.

Water state and pump source clocks were checked. Public CDEC data were retrieved only after all six forecast arrays and their source identities were sealed. These historical replays do not establish an as-issued score.

## Physics

A pumped export from a storage pool takes water and dissolved substances from that volume. By contrast, a simple mean over neighboring channels ignores residence time and possible differences between local and stored water. The export concentration must use the state actually losing water. A gauge downstream can still differ from a well-mixed pool due to stratification, pumping, local inflows or heat exchange.

## Prediction

Water withdrawn from the modeled reservoir should usually improve over the connected channels at Banks HBP. Require the same direction on independent summer and fall starts and do not let an aggregate conceal a consistently worse season.

## Decision

Reject replacing the channel estimate with uncorrected pool water. Keep the existing source provenance rule and the separate 31 December forecasts intact. Investigate measurements near the inlet and the age of water crossing the forebay.

## Limitations

The six earlier periods are archived development histories. Operation, forcing and initial-state methods may differ between studies or from the current model. Historical temperatures can lack future weather. Later CDEC downloads can contain revisions.

## Reproduction

Use the trusted private transport and thermal caches. Never overwrite a historical archive or locked future forecast.

Run python -I tools/validation/canal_banks_seasons_20261231/review.py for a public independent check. See the study guide for private numerical reproduction.

## Record history

- 2026-12-31 · Registered a six-start test with both summer and fall gates before extracting these predictors or collecting these HBP readings.
- 2026-12-31 · An input-only audit found the additional McCormack-Williamson reservoir in some thermal runs. Require identical clocks, intake position, donors and pumping but retain the two original histories separately. Report maximum volume and external forcing differences. We will not interpret them as a joint hydraulic replay.
- 2026-12-31 · Hashed and archived all six estimates before historical measurement collection. Both segment choices failed the registered criteria. No model change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-banks-seasons-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-banks-seasons-20261231.json)
