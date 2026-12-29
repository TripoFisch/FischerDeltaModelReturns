# Mobile and stationary salt observations

Start with [the earlier six-date protocol](restart-atlas.md) and its
`run_group` function. Use the chronological transport, station, point,
prior-analysis and envelope tests there first. This supplement uses the
same archived water. Run the following from this directory. Rebuild
the original weekly local fields from [the September procedure](september.py)
and stability.py before renew.py. The local component is onlymud.

```bash
for s in renew back echo shake
do
    for c in $CASES
    do
        python -B "$s.py" "$c"
    done
done
run_group renew floatstress moveup movedown moveearly movelate movecell medup meddown medearly medlate medcell relup reldown relearly rellate relcell
run_group renew floatsum mixwide mixest mixsparse movwide movest movsparse symwide symest symsparse
run_group renew floatcell pulsefix pulsethrough pulsefive pulsenear bridgehold bridgedif bridgelinear cyclehold cycledif cyclelinear
run_group renew floattwo counterjointnow counterjointlag counterboundnow counterboundlag countergeonow countergeolag
run_group back backstress backup backdown backearly backlate backcell twiceup twicedown twiceearly twicelate twicecell immobileup immobiledown immobileearly immobilelate immobilecell
run_group echo waterbias echooffset echocommon echofrac echoboth echoday echotidal echolight echodense
run_group shake shakerel fracup fracdown fracearly fraclate fraccell bothup bothdown bothearly bothlate bothcell
run_group shake shakecond offsetup offsetdown offsetearly offsetlate offsetcell denseup densedown denseearly denselate densecell
python -B contrast.py
python -B past_only.py fit
python -B past_only.py
python -B meter_forecast.py lock
python -B meter_forecast.py score
```

The original score uses station and issue as the unit. An observed-period
replay can include future boundary data and is not an operational forecast.
Apply the ±3% scale and single 15-minute clock stress before computing error.
Repeated testing on the same dates is a sensitivity analysis. The nominal
5% station-loss guard also applies to the seven overlapping bands. Do not
interpret the count as independent sensor failures. A simultaneous 3% shift
in the opposite direction at issue and verification is especially severe.
Three percent of the RMS reading is a scale reference only. Field installation,
fouling, gaps and real cross-section variation are separate unknowns.

## Which part changes?

- The moving samples are an earlier-condition analysis. A water transfer
  has no phase-averaged reverse step unless specified. A backward attribution
  uses the volume-weighted transpose, then transports the earlier signal to
  issue. The weights are frozen before checking the target readings. Added
  salt is always booked. An exactly neutral alternative can redistribute
  a budget incorrectly between two water bodies.
- The sparse inverse uses the *earlier* 25-hour water maps. The full
  instrument covariance keeps one common gauge error across time. Fractional
  corrections scale by the reach salt prior. Structural rank, numerical rank,
  effective degrees of freedom of the unscaled identity-penalty problem and
  3-location leave-out tests have different meanings. The stress solves
  recheck the nominal arrays before replay.
- In the gauge-only comparison, common=true requires a matching earlier
  observation for the daily repeat as well as the other predictors.
  This can remove time samples within one site and change a winner.
  Common=false omits that comparator. All 8 held sites remain held out
  of the hydraulic start even when a separate gauge product uses local data.
- In the point comparison, use a station forecast only where there are
  adequate prior samples. Otherwise score the unmodified series and flag it.
  The mobile forecast weights the hydraulic estimate by the fraction of
  preceding variability due to tides rather than day-to-day change. The
  offset group needs the actual point warmup. No model warmup was extracted
  for the eight held stations. The 24-hour recent-history outage therefore
  disables all corrections using an 18-of-25 hour warmup. Its lookback
  remains within seven days, with a 75% minimum over the other six days.
  A centered filter sees only the projected model series. Smoothing cannot
  use future station targets. The meter product affects no fluxes or fields.
- QUAL is matched on the three archived dates. Keep the five closer sites
  and the wider seven separate. A win count can hide a much larger loss.
  A comparison still using the original estimate is not a new point win.

Use network-errors.csv for nominal and perturbed holdout detail. Use
meter-errors.csv for daily and grouped scores. Missing station support
is not zero error. Keep every original comparator and every rejected arm.

