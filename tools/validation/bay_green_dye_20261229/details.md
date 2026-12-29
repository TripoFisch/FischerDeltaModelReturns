# Individual stations and sensitivity to signs and timing

The following historical numbers are approximate because every plotted curve was digitized by hand. Integer-minute results reflect the numerical comparison of those curves, not the accuracy of the original sampling times. [The field ledger](geometry.json) lists the observed clock range for each current record and the number of concentration anchors used. [The score definition](design.md) describes the primary interval and the shorter support sensitivity.

## August 3–4

Time in minutes required to align normalized concentration records. [Each trace](aug-paths.json) includes its peak count, time above half peak and signed passage volumes. The joint reconstruction in the last column of this table uses only velocities at the five surveyed sites. Its directly comparable controls are in [the projection study](projection.md).

|Site|Signed measured speed|Depth adjusted|Tide volume only|Joint projection with depth|
|---|---:|---:|---:|---:|
|Foster Golf|74|92|91|87|
|Cherry Street|107|97|71|65|
|42nd Street|145|135|266|31|
|East Marginal Way|434|160|16|20|
|Boeing Bridge|149|144|48|34|

The volume-only case came close in the lower estuary despite losing an observed passage farther upriver. The depth correction hurt at Foster. Each span beyond East Marginal lacks a surveyed cross-section in the drawings used here. The source reports possible calibration changes at 42nd Street and Boeing. A late secondary rise at Boeing extends to record closure. It is possible to obtain a close conditional score there without accounting for all dye leaving the study area.

## September 9

Absolute time errors in minutes, with the same definitions. See [full records](sep-paths.json) and [conservative follow-up results](sep-projection.json).

|Site|Signed measured speed|Depth adjusted|Tide volume only|Joint projection with depth|
|---|---:|---:|---:|---:|
|Skiff 1|11|5|13|5|
|Foster Golf|32|28|20|27|
|Skiff 2|69|35|69|46|
|Cherry Street|80|81|60|37|
|Freeway Bridge|64|50|52|44|
|42nd Street|72|46|14|15|
|119th Street|51|28|720, absent|7|
|East Marginal Way, very weak|23|12|473, absent|473, absent|

The Foster and Skiff 2 records stop during the return. The final East Marginal signal is so small that an endpoint shift could alter its relative height substantially. The September release did not document a complete following ebb. Avoid interpreting the absent third passage as a failed forecast.

## At Cherry Street

The August three-window exposure shares were measured as 59%, 25% and 16%. The full signed interpolator gave 34%, 39% and 27%. With time-varying depth the shares became 36%, 38% and 26%. A uniform bank delay combined with depth gave 39%, 36% and 25%. The first pass still carries too little exposure in each reconstruction. Compare [the six-minute histories](aug-curves.json), [September histories](sep-curves.json) and the sign-window tables in each result. The six-minute records are display samples. The scores use all two-minute bins.

A wake sensitivity with the same underlying motion gave curve errors at the fast and slow samples of 99 and 176 minutes in August, then 81 and 39 minutes in September. The location within the moving water can change a conclusion. There is no basis for choosing which sample to report after seeing a score.

## Sensitivity

At the nominal river coefficient the August error changed by 1.6 minutes between 30 and 15 m. A 10% reduction in assumed current changed it by over an hour. Shifting the effective meter 100 m downstream gave 164 minutes and shifting it upstream gave 197. Removing the Cherry velocity reading itself gave 133 minutes. A small positive bias of 0.03 m/s lost an entire arrival. The [August](aug-probing.json) and [September](sep-probing.json) records preserve the other sensitivities. A change in the largest of two similar peaks can produce a very large difference in peak time with little movement of the whole curve.

Across 181 completed initial and first follow-up dye runs, every recorded section residual was below 3 × 10⁻¹⁵ of the injected mass and no intermediate mass was negative. The [synthetic cases](synthetic.json) separate physical forcing from the travel and spread introduced by the finite grid and upstream boundary. All errors are conditional on supplied velocity and stage support.
