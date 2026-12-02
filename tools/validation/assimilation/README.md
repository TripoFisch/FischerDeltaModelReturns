# Starting the salinity from the gauges: the hindcast skill check (#192)

Does a forecast on our own transport block do better when it starts from the gauges' salinity than from the model's own state? This check answers that on the Delta's network. It runs on a finished live run, against gauges the analysis never saw.

- **The maths:** `fdmr_plugins.transport.assimilate`, optimal interpolation along the channels.
- **The region's side and this check:** `fdmr_runner.assimilation`.
- **The gauges:** `regions/sf-bay-delta/dsm2.toml`, `[assimilation]`.

## What it does

1. **The free run.** Our block carries EC over a live run's whole HYDRO tidefile from QUAL's start, with QUAL's own inputs. That is the run's ~120 days on measured inputs, then its 14-day forecast.
2. **The forecasts.** Every 3 days, from 30 days in (the spin-up) up to the run's own time, a 14-day forecast starts from the gauges, in each way asked:
   - `once`: one analysis at the forecast's start, as a live cycle would make it;
   - `cycled`: three analyses a day apart, the last at the forecast's start.
   Each way is a mode, a correlation length and a base (the conductance whose excess is corrected in log space).
3. **The analysis.** Each gauge's tidal-day mean (25 h) is compared with the model's at the same times. The log ratio of their excess over the base is spread along the channels with correlation exp(−s/L). One gauge's correction is 1/(1 + r) of its error at the gauge, with r = 0.25. A gauge more than a factor of 3 off is taken for a fault.
4. **The score.** At each gauge, the forecast's daily mean is compared with the measured daily mean, lead day by lead day, over the same 15-minute readings. The free run is scored on the same days. Errors are relative, |model − measured| / measured. Skill = 1 − assimilated error / free error.
   - **Held out**, never given to the analysis: the validation page's five EC checks (Port Chicago, Collinsville, Emmaton, Antioch, Jersey Point) and three interior stations (Old River at Bacon Island, Middle River at Middle River, Prisoners Point). The output gives each one's distance along the channels to the nearest gauge given.
   - **Given:** 35 CDEC conductance stations across Suisun Marsh, the Sacramento, the central and south Delta and the San Joaquin. Their scores show only what the analysis did.

## Limits

- **The flows are the run's own.** They come from HYDRO on measured inputs up to the run's time and on the forecast's inputs after it. A forecast starting more than 14 days before the run's time is scored on known flows (`held_out_known_flows`). It tells how long a corrected start lasts, not how the forecast's own inputs err.
- **The salt is our block's, not DWR's QUAL.** QUAL publishes the Delta's salinity and cannot start from an analysed state. The default (`use = false`) is unchanged.
- **The settings are FDMR's starting choices.** They are L = 10 km, r = 0.25, base 100 µS/cm (just under the Sacramento's own conductance at Hood) and a 25-hour window. The check tries other lengths and base 0 beside them. None is fitted to the held-out gauges.

## Runner commands

These are for the coordinator. Run one job at a time, as fdmr, capped at 3 GB and niced. Only Python changes, so the runner's installed `fdmr_py` is enough. The live store is only read: `--fetch` backfills the gauges' conductance from CDEC into a scratch store of the check's own. The run folder is hard-linked first, so a cycle's pruning cannot take the tidefile away mid-job; it costs no disk. QUAL's own inputs are read at the start from the original folder, so start within a few hours of the cycle that made it.

From a checkout on the PC, the branch's code into the container:

```sh
git fetch origin && git archive origin/claude/assim-192 python regions tools/validation/assimilation |   ssh webserver "pct exec 705 -- su fdmr -c 'rm -rf /tmp/fdmr-192 && mkdir -p /tmp/fdmr-192 && tar -x -C /tmp/fdmr-192'"
```

Then in CT 705, as root:

```sh
# 0. The newest finished run, hard-linked.
RUN=$(ls -1d /srv/fdmr-data/delta/sf-bay-delta/runs/2* | grep -v asof | tail -1); echo "$RUN"
mkdir -p /srv/fdmr-data/scratch/assim192 && cp -al "$RUN" /srv/fdmr-data/scratch/assim192/$(basename "$RUN")
chown -R fdmr:fdmr /srv/fdmr-data/scratch/assim192
R=/srv/fdmr-data/scratch/assim192/$(basename "$RUN")

# 1. The check: five ways, about 30 forecasts each (estimated 1-2 hours, under 2 GB).
systemd-run --unit=fdmr-assim192 --uid=fdmr --gid=fdmr -p MemoryMax=3G -p Nice=15 \
  --setenv=PYTHONPATH=/tmp/fdmr-192/python --working-directory=/tmp/fdmr-192/python \
  /bin/sh -c "/home/fdmr/venv/bin/python -m fdmr_runner.assimilation skill ../regions/sf-bay-delta \
    $R /srv/fdmr-data/scratch/assim192/gauges.sqlite \
    /srv/fdmr-data/scratch/assim192/skill_192.json --fetch \
    --ways once:10000:100,cycled:10000:100,once:5000:100,once:20000:100,once:10000:0 \
    > /srv/fdmr-data/scratch/assim192/skill_192.log 2>&1"
```

Watch it with `journalctl -u fdmr-assim192 -f` or `tail -f /srv/fdmr-data/scratch/assim192/skill_192.log`. The log prints the free run's time first. If that is over 10 minutes, stop the job (`systemctl stop fdmr-assim192`) and rerun with `--every-days 6`.

Please drop `skill_192.json` and `skill_192.log` into the notes folder. The log ends with the tables for this README. Then remove the scratch folder (`rm -rf /srv/fdmr-data/scratch/assim192 /tmp/fdmr-192`).

## The rule for the default

`use` stays false unless the held-out gauges' mean relative error is clearly lower than the free run's at lead days 0 to 2, by 10% or more, in one way, and no worse than 2% at any later lead day. It must also hold on the known-flows forecasts alone. Even then, switching it on needs our block to publish the Delta's salinity, the `ours` version's, in place of QUAL's on our flows (#214).

## Results

Not yet run: the runner's results go here.
