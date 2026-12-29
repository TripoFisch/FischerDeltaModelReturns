# Prior salt, exchange and clock controls

Work only in an isolated new study copy. The [initial field](compound-replay.md), [western monitors](western-replay.md) and [verification](verification.md) instructions supply the prior experiments and their stored arrays. Use the 2.1.3 build and pinned trial transport tree from the hybrid study. For these transport experiments use the same prior study PYTHONPATH as there with the hybrid tree first and the Montezuma study available for helpers. Use one numerical thread per process and immutable input snapshots. No publicly issued forecasts are changed.

## Combining Bradmoor and earlier salt

Reproduce the separate Montezuma experiments for bank45, barct and deepct, including the channel geometry, valve schedule and 45 m terrain, before the operations below. Use the same MC and SCR roots in the working environment. Preserve each profile's own hydraulic and chemical history, even when the other run seems similar. Run `python -B island_carry.py DATE ARM` on each of six dates and each of bank45, barct and deepct. The implementation checks independently archived arrays and the central flow history before using the changed warmup. Completed join files contain geometry, flow digests, wet cell counts, volume, exchange and closure.

The prefixes basegrid, bankturn and lowturn correspond to those three profiles in order. For each prefix evaluate bare, week, fixed, fixedratio, fixedshare, weekratio, weekshare and path by concatenating with no space. The path trial uses the previously frozen half-tide displacement weights. Ratio weights restrict the change by the smaller starting concentration divided by the larger. Shared corrections use common signed support. Hold the marsh water and number of cells fixed when changing the starting concentration. Nonnegative starts must account explicitly for all added conductivity times water volume.

Run `python -B variant.py lock bankturnbare bankturnweek` then `python -B variant.py assess`. Use the original point formulae, unchanged inputs and existing held-station convention. The extra-date sensor outputs repeat the original point-only control since there is no equivalent hydraulic mesh run for that date.

## International transfer to Delta channels

Run `python -B replacement.py prepare $CASES` once. Use the same chronological cases aug19 sep03 oct03 oct18 nov02 nov19 throughout. The last 300 five-minute records supply the speed, variance, volume range and survey support. The field study in [residence](residence.md) is a mechanism test. Dividing its additional diffusivity in square metres per second by the prelaunch mean speed gives a candidate dispersion length in metres. The actual five-minute exchange uses absolute current speed times this length. A zero length removes that physical term but leaves advection error.

Use `python -B replacement.py DATE TAGS` with each listed group of space-separated tags. The group name is only the label used to combine the six dates later.

| Group | Tags |
| --- | --- |
| riverdisp | unchangedd variance floor added allreach quiet |
| shelfdisp | shear shearfloor twoprocess simple widthmix |
| mixclock | implicit ivar ten iten |
| pocketsalt | drypocket simplepocket |

The five additional tags shortpocket, mainpocket, longpocket, lowpocket and centralpocket fail the all-date volume gate. Rerun them only on the other five dates after the full volume audit. Inspect exposed-water.csv rather than running through negative mobile water. Run `python -B receding.py prepare` to reproduce feasible-pockets.csv and exposure checks from these files. Run `python -B receding.py DATE TAGS` on exposure (nobank moving toe uppertoe) and reflood (lowwet middlewet shelfwet slopewet). Opening water carries channel concentration. Draining water returns at stored concentration. Keep the zero-volume identity and record inventories at every split.

## Time integration and scoring

Run `python -B timeclock.py DATE TAGS` for fixedtime (econtrol icontrol aligned edouble idouble) and twotime (halfclock halfmatched halffine twothirds). The script verifies the exact hybrid transport source before copying its advance method into the isolated calculation. No package file is altered. The raw, no-policy hybrid control must reproduce historical readings exactly. An initial attempt stopped at the package hash guard before any salt step. Pinning the actual study copy and using the internal advance method fixed the harness. The explicit portion of channel exchange is included in the draining constraint. The two analytic controls are built with `python -B oscillator.py`. They use the internal face limiter and the same substep-count rule on a periodic surrogate, without network junctions or external loads.

For each complete group, in this order, run the following with its label and tag set. Include the three mesh groups for which each tag has the group prefix.

```sh
python -B region_review.py "$group" fixed $tags
python -B execution.py "$group" $tags
python -B new_stations.py "$group" $tags
python -B mud_error.py "$group" $tags
python -B compound_audit.py "$group" $tags
python -B western_scores.py "$group" $group
```

Run `python -B branch_metrics.py first`. Compare like records only. In the derivative tables bias2 and osc2 sum to the change of mean squared error, in squared µS/cm. The first is the change in squared mean bias and the second is the change in centered squared error. High and low group sites by the original sign of model minus observation. The two DSM2 comparison columns report the mean Sturgeon error minus DSM2 error on the three overlapping dates Oct 3, Oct 18 and Nov 2. Columns ending in n report wins. A station or date omitted in an influence calculation does not remove it from the underlying forecast. These unweighted station-start results also show why improvements at saltier sites can raise the mean while losing at more freshwater meters.

