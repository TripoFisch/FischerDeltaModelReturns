# Can river temperature forecasts share a slow thermal signal at new measurement sites?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-thermfront-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The ten additional instruments favor borrowing the modeled thermal trend from other channels. That benefit does not hold up every week or across both groups.

## Question

Can a point forecast initialized from measured temperature and driven by a slowly changing thermal signal from other channels outperform local change, holding and the uncorrected solver in the expanded group?

## Method

The climate forcing can move many Delta channels in the same direction. A shallow thermometer also has a local daily cycle and may see an offset relative to its channel. Test a portable point forecast on the ten additional mapped instruments, without using a successful thermometer as a chosen donor. Keep measured temperature entirely separate from the solver water and its heat ledger.

## Measured

The ten additional mapped CDEC temperature stations on 40 qualifying station-start pairs with 18,031 measurements. The six earlier stations have 39 pairs with 50,345 measurements. Use seven equal-weight starts and score each site first.

## Results

Registered before comparing these estimates.

On the additional thermometers the model scored 0.97931°C and holding 0.98318°C. Anchoring local modeled changes to the latest observation scored 0.98589°C. Sharing half the gradual change gave 0.90140°C and sharing all of it gave 0.86202°C.

Using all the shared change reduced daily-change error from 0.37401 to 0.35422°C. Yet the second-week score was 1.04528°C versus 1.01275°C for simulated water. Eight of ten sites but only two starts beat both baselines. Using the recent mean as a thermal reference instead scored 0.92377°C.

The earlier group reproduced 0.81555°C in channels and 0.84688°C for holding. Sharing half gave 0.68335°C, behind the existing local point forecast at 0.54180°C. Simple local changes scored 0.67105°C there.

## Physics

Distant sites can share a thermal forcing while differing in tidal fluctuations. This is a point forecast. A common slow signal does not imply physical water exchange between its members.

## Prediction

Mean error improves in the expanded group, while start omissions, individual date support and the second week fail.

## Decision

Do not replace the channel estimates. Check whether the previous residence-aware forecasts offer better slow changes than raw water temperatures.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

These are forecasts at measurement points. No temperatures in the underlying simulation change. Sites on one river and dates within a season are not independent. The retrospective archive cannot certify timely receipt.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_thermfront.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:47:00.150960+00:00.
- 2026-12-30 · Do not replace the channel estimates. Check whether the previous residence-aware forecasts offer better slow changes than raw water temperatures. Recorded at 2026-12-30T16:56:16.217636+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-thermfront-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-thermfront-20261230.json)
