# Does pre-issue exchange leave a temperature anomaly in storage pools?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondmemory-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Giving the pools a thermal history improves daily changes but does not repair the forecast. Ignoring heat carried out of storage is physically untenable.

## Question

Can a thermally consistent starting state account for the temperature losses from turning on pool exchange only after launch?

## Method

The downstream channels carry temperatures accumulated during the earlier simulation. A pool initialized without a surface term also has that history. The first trial switched the atmosphere on at issue and improved daily changes while worsening temperature levels. Estimate the missing pool heat through the earlier restart window before allowing this heat to flow downstream.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

The 143 or 147 hours of pre-issue history produced estimated pool temperature increments between −4.50 and +0.80°C. The weighted pool anomaly and tracked export closed to the registered tolerance.

Carrying the anomaly with continued surface exchange gave 0.83110°C channel and 0.54220°C point error, versus 0.81555 and 0.54180°C in unchanged forecasts. Starting with no earlier pool heat had scored 0.82451 and 0.54262°C. Daily-change error fell to 0.24957°C.

The launch-only intervention gave 0.53627°C at the point but 0.82076°C in channels. Channel error rose inland by 0.01882°C and only one station's channel improved. The no-export sensitivity crossed the allowed temperature bounds on five of seven starts. Its recorded scores include those five required unchanged initializations and cannot validate zero export.

## Physics

The initial accounting estimates heat still present at launch after passage through each storage volume. It excludes heat that already left, so it cannot reconstruct earlier warming in nearby channels.

## Prediction

The earlier thermal state alone has a small point advantage. The transported channel error, regional and second-week criteria fail.

## Decision

Reject these initial conditions. Keep the explicit outflow test and the energy guard for future storage experiments.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

Storage volumes and flow directions are represented by the archived hydraulic replay. Exported temperatures and return pathways are not independently observed.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_residence.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:34:48.653743+00:00.
- 2026-12-30 · Reject these initial conditions. Keep the explicit outflow test and the energy guard for future storage experiments. Recorded at 2026-12-30T16:45:11.107739+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondmemory-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-pondmemory-20261230.json)
