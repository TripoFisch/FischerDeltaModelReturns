# Could a spread of arrival times keep the daily heat signal from arriving too abruptly?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changetanks-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Adding transit delays increased average full-window error. Delaying only part of the signal by the local replacement time came closest.

## Question

If the imported heat has passed through both fast and slow pathways, will a travel-time distribution improve timing across the network?

## Method

The donor trends are inferred from multiple channels with different transit times. Instead of applying every new heat increment instantaneously, compare the averaged effect of material reaching the observation point immediately or after temporary storage.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

Routing half the increments through two temporary stores gave 0.5094°C at six sites and 0.6765°C at ten. Routing the entire signal gave 0.5126 and 0.6794°C. The unaltered pair gave 0.5066 and 0.6740°C.

With exchange rates from modeled volumes and throughflows the errors were 0.5072 and 0.6743°C. At the ten, error in changes fell slightly to 0.35295°C from 0.35313°C. This remained higher than 0.35217°C with the original physical driver alone.

## Physics

Signed temperature increments were retained in idealized storage or released. Their numerical sum closed at each site. Tidal exchanges can move the same parcel repeatedly, so absolute throughflow supplies only a hypothetical rate.

## Prediction

The launch intervals included possible losses. Each delay option increased errors in the later week and in full-window temperature, even with the four-hour reporting penalty.

## Decision

Reject the extra storage. Keep the direct transport timing for the next diagnostic.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changetanks.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:37:46.657664+00:00.
- 2026-12-30 · Reject the extra storage. Keep the direct transport timing for the next diagnostic. Recorded at 2026-12-30T18:41:01.510411+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changetanks-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changetanks-20261230.json)
