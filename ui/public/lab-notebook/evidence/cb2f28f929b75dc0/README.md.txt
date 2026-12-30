# What a newer report can and cannot rescue

A decision at the first warning issues an unchanged estimate. A later estimate is allowed only at the first newer measurement receipt within the stated delay limit. Already elapsed verification times stay on the original estimate, even at an exact timestamp tie. Revised values are therefore shorter-lead forecasts. No earlier release, ordinary flow, measured target or score was overwritten.

## Ordinary alerts

| Receipt scenario | Window | Alerts tested | All measured targets | Targets reached by a revision | Original RMSE | With revisions |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Uniform 15 min | 1 hour | 58 | 232 | 174 | 70.79 | 35.69 |
| Uniform 15 min | 24 hours | 54 | 5,180 | 5,126 | 73.54 | 12.20 |
| Surviving writes | 1 hour | 2 | 8 | 0 | 4.18 | 4.18 |
| Surviving writes | 24 hours | 2 | 192 | 183 | 8.11 | 5.08 |

Errors are m³/s, with the longest allowed 120-minute wait. All uniform-delay revisions in this table actually needed just 15 minutes. On the one-hour test this left an average of 30 minutes lead for each revised target and improved 43 of 58 decisions while worsening ten. The unusually large Vernalis change accounts for much of the pooled gain. Other USGS one-hour error fell from 10.26 to 7.24 and CDEC fell from 3.07 to 2.17. Bypasses worsened from 0.70 to 0.77 over one hour and from 0.83 to 0.96 over a day.

On the surviving clock the two alerts had no subsequent reports in time for any first-hour revision. Their daily estimates improved after waiting an average of 69.725 minutes. Both clock scenarios failed the full transfer rule. An earlier reading at Vernalis was absent at its initial surviving report, so the numerical trigger was unavailable at the point where it might be most desirable.

## Artificial disturbances are a separate challenge

For example, in the 15-minute scenario with tenfold inputs, the one-hour comparison covered 790 scheduled decisions and 3,075 targets. The original undisturbed hold was 6.02 m³/s. After disturbing just the current input the corresponding error was 1,256.20. Prospective revision could still leave 639.17, because the past was not rewritten. These are imposed faults, never a claim about actual measured flow or actual issued forecasts.

The complete evidence reports both absolute and squared errors against measured targets, lead lost and coverage, no-action, prior-substitution, four expiry limits, and an unconditional later refresh. Every initial natural-alert reference matches the [independent review](../budget216_misses_20261230/README.md).

## Reproduction

Use the [preceding setup](../budget216_misses_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BA=$V/budget216_latency_20261230
export PYTHONPATH="$PWD/$BA:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BA/check_latency.py"
python -B "$BA/update_budget.py" "$REF" "$OUT/latency.json"
cmp "$BA/results.json" "$OUT/latency.json"
~~~
