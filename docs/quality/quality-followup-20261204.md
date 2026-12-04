# December 4: measured progress and the next physical gaps

The next round is now documented in [soil drainage, Sacramento operations and
salinity transport](physical-storage-and-transport.md), with the original
comparisons below preserved as the starting point.

The five priorities now have executable comparisons and retained results on
the new compute server. The strongest new physical improvement is a fixed
soil-storage candidate in a separate January runoff window. None of these
experiments yet warrants a blanket river-speed, runoff or salinity change in
production, and fourteen-day forecast skill remains unestablished.

Physical correctness and forecast skill are separate assessments. A verified
conservation, units or connectivity repair can be retained even before an
aggregate score improves; it makes later experiments more trustworthy. An
uncertain physical hypothesis still needs evidence. In particular, a closed
connection must not create a hydraulic shortcut, but 25 hours of zero flow
alone does not prove a gate is closed or that errors on its two sides are
uncorrelated. The tested graph primitive is retained with that distinction.

The completed [isolation-policy check](../../tools/validation/assimilation/diagnose_transport_connectivity.md)
gives only a 0.0076% storm MAE reduction,
then slightly worsens both October 3 and November 2 transfer windows; October
also fails the predeclared station-regression limit. The reserved October 18
window remains unscored. This is useful evidence against that automatic policy,
while the tested ability to split a genuinely closed connection remains useful.

| Priority | New evidence | Decision and next gate |
|---|---|---|
| [Matched contest](../../tools/validation/matched_contest/README.md) | Three-region snapshot; longest prospective support17.47h. Some temperature corrections beat raw sources; salinity loses strong simple competitors. New issues freeze baseline histories before publication. Actual coastal radar comparison recovered. | Deploy provenance/reliability repairs. Accumulate independent issued events and complete elapsed day14 support; keep revised-history comparisons separate. |
| [Runoff storage](../../tools/validation/runoff_storage/README.md) | January RMSE29.26→10.87m³/s versus persistence18.21; November improves over CN but still loses persistence. January volume14.88 vs23.06Mm³ and peak55.81 vs102.22m³/s. | Keep experimental. Map the unsupported21.46% soil area, which supplies89.46% of predicted January excess, then add independently constrained drainage/baseflow and channel losses. Better total scores do not establish the right runoff pathways. |
| [Freeport timing and water](../../tools/validation/river_budget/FREEPORT_DIAGNOSIS.md) | Local observed-Verona boundary separates upstream error. Half the old local wave lag improves the pulse72.15→59.39m³/s, but the storm prefers a different case. Simultaneous subreach ledgers cancel their internal boundary exactly. | No universal lag promotion. Resolve operations/diversions and modern channel/storage geometry; retain1987–98 section assumptions and distinguish wave from material travel. |
| [Full tracer curves](../../tools/validation/river_hydrograph/FIELD_CURVES.md) | Full injected mass and late arrivals expose timing/width errors hidden by sampling-window normalization; finer step/more particles do not remove large early arrivals. Independent bridge hydraulics replace dye-derived velocity in this diagnostic. | Constrain reach-average velocity and transient storage. Maryland is reused diagnostic evidence; Willamette is a measured target inventory. The June2005 Mossdale report contains simulated2000/2001 releases, not observed2005 dye. Historical replay remains unfinished. |
| [Salinity attribution](../../tools/validation/assimilation/diagnose_transport.md) | At Port Chicago116.5h, inland negative increments contribute−267µS/cm of the total−300µS/cm change. Local positive contribution is only+26.6. Separate runs nearly reproduce the combined change. | Fix spatial/water consistency before increasing nudging. Test hydraulic isolation using only pre-origin flows, then independent events; retain station/lead and absolute-error gates. |

The GEFS collector and verified transfer remain active. Weather completion is
not runoff validation: the prior complete-weather experiment failed its runoff
gate. One compute slot remains reserved for collection; research uses one
bounded slot within the shared container allocation. No live assimilation or
GEFS runoff switch is enabled by this increment.

The immediate physical work is now specific: repair the unknown-area runoff
budget and missing recession pathways; acquire modern Sacramento reach and
operations constraints; distinguish tracer residence-time tails from numerical
spreading; and stop salinity corrections from crossing hydraulically isolated
connections while retaining real open paths. Retain verified conservation,
units and state repairs separately from forecast-skill decisions. Uncertain
return fractions, operating boundaries and transport assumptions need direct
constraints and matched, independent comparisons before operational promotion.
