# Follow-up to the slough failure

The [regional trial](regional.md) moved primary wins from 18 to 25
but failed at Montezuma Slough on both December 15–19 repeats, by as
much as 19.6%. Its northern and central subset is tested separately
(`inland`). Keep the 5% safeguard. These are follow-up experiments on
previously examined dates.

* `branches` assigns the middle main-stem connectors to the nearest
  connected central reaches instead of applying Antioch upriver or
  leaving an unadjusted gap. Give 49 to Dutch Slough, 48 and 83 to
  False River, 46 and 47 to Prisoners Point. Give these extended
  reaches the existing river length scale of 10 km. Give Mossdale
  its own upstream section, channels 1–10 at 10 km. Leave Holland
  out. Using its reading in just 117 still raised the short-range
  error at Bacon Island by 8.3% in development. Use only the inland
  starting gauges for this arm, plus the original three.
* `confluence` also uses Antioch and Emmaton but stops before 53 and
  436, the two channels touching the entrance to Montezuma Slough.
  Use the shorter 3 km length on these two arms to allow for adjacent
  branches. No slough observations. `slough` instead keeps the full
  regional western arms and initializes 511–513 from MSL at 10 km.
* `shoal` adds a separate tracer dispersion class to `confluence`.
  Try half the supplied mixing length on the two wide Grizzly Bay
  channels and the three adjoining broad reaches 448, 449, 451, 572
  and 573. This is a trial of weaker along-channel exchange within
  a broad bay. The factor is an empirical sensitivity, with no claim
  of a surveyed value. On Dec 5/7/9 and 6/8/10 it cut Grizzly Bay
  development error about 17% versus the deployed solver. Increasing
  exchange instead worsened this gauge over 12%. Require a gain at
  Grizzly Bay on all four groups for promotion of this class.
* All four arms include the [marsh physics](marsh.md). Use the
  [original checks](protocol.md), including the full lead windows and
  all gauges. Prefer more raw primary wins among passing options,
  then lower median relative RMSE. Include failures in the record.
  No additional selection on the magnitude of any individual win.

The regional and follow-up experiments share the same development
dates and evaluation dates. They cannot establish future forecast skill.
