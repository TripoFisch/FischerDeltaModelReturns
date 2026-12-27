# Reproducing the Newberg calculation

[The original CI run](https://github.com/TripoFisch/FischerDeltaModelReturns/actions/runs/52079301544/job/161031991138)
reported a mismatch in the [December 27 replay](../river_forcing_20261227/README.md).
Ten values differed by one representable step each. All were root mean
square errors or repeated values in their reported ranges. For example,
101.89366065228722 and 101.89366065228724 rounded to the same printed
error. The same effect was reproduced independently with Python 3.13.5
on Linux. The original study was calculated on Windows with Python 3.14.7.

The [plan](protocol.md) allowed a very small tolerance if necessary.
Using multiplication to square the residuals gave exact equality on
both systems. Changing the addition of the translated changes alone had
no effect on either system. We kept the strict full-file check on the
calculated results. The two input series, 951 observations, choices of
forecast vintage, errors on file and advancement rule remain unchanged.

| Arithmetic | Windows differences | Linux differences |
| --- | ---: | ---: |
| Original | 0 | 10 |
| Multiply residual by itself | 0 | 0 |
| More precise summation alone | 0 | 10 |
| Both adjustments | 0 | 0 |

Run `python -B -I probe.py` from this directory to compare the
[original script](original/travel.py) and the [current implementation](../river_forcing_20261227/travel.py).
The earlier notebook pages now point at the unchanged original bytes. The
active script uses direct products. The frozen [results](../river_forcing_20261227/results.json)
remain the only reference. No observations are downloaded or refreshed.
