# Does a shared energy level improve the flow split?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-energyroute-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Using the full modeled velocity head made the main-channel and overflow split worse. Half recovery also lost accuracy.

## Question

Can a two-path law using different velocity heads recover the observed split and gauge stage more accurately?

## Method

Solve parallel flow with integrated submerged-strip conveyance. Invert a common energy that includes different velocity heads estimated by the model. Challenge with no or partial energy recovery and an ideal critical-depth alternative.

## Measured

Use total measured flow alone at prediction, with complete year exclusion. Compare split and station error by quality group, offsets and year, and verify nonnegative flows, monotonicity and balance.

## Results

The smooth-strip control missed each branch by 11.64 m³/s and station level by 11.13 cm. Half recovery raised these errors to 13.13 m³/s and 13.42 cm. Full recovery raised them to 18.56 m³/s and 16.51 cm.

Even on the three matching-offset surveys the smooth bed went from 6.83 to 21.87 m³/s split error with full recovery. On the three Good or Fair reports it went from 5.68 to 13.20 m³/s.

The rectangular path estimate worsened from 13.34 to 21.22 m³/s at full recovery. A fixed-width ideal crest paired with the smooth main channel missed by 34.27 m³/s.

## Physics

Local velocity head matters to energy, but assuming equal total energy at two separately measured sections neglects unequal losses and backwater.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Reject both shared-energy changes. Additional observations of the downstream control are preferable to selecting a recovery fraction from these seven events.

## Limitations

The gauge was represented by main-channel water level. Four of the seven surveys had different offsets between branches. No synchronous upstream and downstream energy profile was available.

The comparison assumes a supplied observed total flow. It does not verify an operational flood forecast.

## Reproduction

Use the offline steps in tools/validation/delta_flood_transects_20261230/README.md. The replay requires the previously checked Woodland field, terrain and map caches. Eight numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered before evaluating energy-based predictions. Prior split and level comparisons are known.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All eight result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-energyroute-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-energyroute-20261230.json)
