# Where does the Delta salt forecast go wrong?

The selected transport often predicts the salt **level** better than DSM2. Predicting the **change** is harder. In the first group, Sturgeon beat DSM2 on levels at 30 of 31 records but beat the last reading at only seven of 24. Over 25 hours it beat both DSM2 and a flat line at one station, Mossdale (MSD). No record repeated that result across the four main groups. These are short December development replays through hour 119. The locked forward comparison and day 14 are outside this study.

We registered three questions on December 28 UTC. After seeing the result for 25 hours we registered two more on whole cycles. The latter are follow-ups on the same data. The previous Old River adjustment remains in the control. None of the diagnostics changes solver state, forecasts or station readings.

## Same observations, different questions

A record can represent a sensor rather than a distinct water body. FFFC1 and RYEC1 use practical salinity (PSU). The other records use conductivity in µS/cm. We never average those units. Stations have equal votes in counts of wins. Lower root mean squared error (RMS) wins, using unrounded values. The 5% rule is a margin, not a statistical significance test. Bias is forecast minus observation.

Each row below uses hours 6 through 119 after issue. Level comparisons require the same readings for the full panel and a complete last value for the hold. To score change over six or 25 hours, require both endpoints inside a band in one issue, with exactly that spacing on both nominal and observation clocks. Holding predicts zero change even where the starting observation is unavailable. That does not supply a missing level. The short set has 506 rows across four starts, no qualifying site and no exact increments. It remains in the data. A site needs 24 comparisons in at least two issues.

| Starts | Levels vs DSM2 | Levels vs hold | Six hours vs DSM2 / zero / both | 25 hours vs DSM2 / zero / both |
|---|---:|---:|---:|---:|
| First ten | 30/31 | 7/24 | 13 / 15 / 7 | 7 / 3 / 1 |
| Later ten | 28/31 | 6/24 | 11 / 15 / 7 | 8 / 3 / 0 |
| Five intervening | 29/31 | 9/24 | 16 / 16 / 11 | 16 / 12 / 7 |
| Five evening | 29/31 | 7/25 | 19 / 16 / 11 | 14 / 12 / 7 |

All 31 qualify for each full-band change comparison in those four groups. The first ten supply 20,923 six-hour and 15,162 day-to-day changes. GLC, HUN, MDM and PCT beat both alternatives over six hours in all groups. Only HUN and MDM beat both by over 5% every time. The same sites survived the publication clock. Middle River (MDM) predicted the right direction on 75.5% of nonzero six-hour changes, yet its change standard deviation was only 46% of observed. Its RMS was 19.36 against 23.50 for DSM2 and 29.08 for no change. For 25 hours the corresponding numbers were 9.33, 8.33 and 9.84. At Port Chicago, Sturgeon's small six-hour edge did not extend to the first group's absolute level.

In the first group, Holland Cut, Bacon Island and TRN beat zero change at six hours but lost to the last reading on levels. PPT did the opposite. An error in water already present can survive several tidal swings. A six-hour difference is approximately half a semidiurnal tide. It cannot identify a specific constituent or distinguish speed, phase and mixing on its own.

## What a constant offset could fix

Within each issue, separate the sum of squared errors into the sample count times the squared mean error and the sum of squared departures from that mean. Repeat with each reading time sharing one vote over its issues. The split closes to relative 1e-10. The residual RMS is an optimistic floor. Subtracting a mean error known only after the forecast would leak future information.

The mean accounted for over half of the error on both weightings at 21 records in the first set. Ten did so on all four main sets and both clocks, including the two Old River records, Grizzly Bay and First Mallard. Even the perfect retrospective offset at Highway 4 leaves 29.13 µS/cm RMS compared with 15.06 for holding steady. At Bacon Island the floor is 31.91 against 19.57. A constant shift alone cannot win there.

## What happens after the first complete cycle?

For these follow-ups, keep only complete hourly cycles covering 6–30 and at least one of 31–55, 56–80 or 81–105 hours within a forecast. Exclude the incomplete tail. Require exact spacing throughout and the same reading phase across cycles. The publication sensitivity uses the integer hour after publication. Pair each later cycle back to the first and split the 25 change errors into the mean shift and its residual shape, also sharing a vote among repeated target cycles. The residual includes timing and amplitude. A 25-hour block approximates two lunar semidiurnal periods. Other constituents, changing freshwater and changing tidal amplitude remain.

Of 9,075 primary later hours, 9,025 support a comparison in at least two issues at the same site. ANH and RYEC1 lack that support. Nine sites have over half their change error in the mean on both weightings, across all four groups and both clocks. Six, including Middle River, consistently have over half in the shape. The rest are mixed or lack support.

For each site we then asked what would happen if we simply replayed the first 25 modeled hours, or kept the first modeled mean and added each later cycle's modeled departures from its own mean. Neither uses a later observation. Neither conserves salt across the network. No reconstructed concentration was nonpositive. Pool the later complete cycles within each site and group. The first group gives the following RMS errors on identical targets.

| Record | Hours / issues | Sturgeon | Repeat first | Keep first mean | DSM2 | Last |
|---|---:|---:|---:|---:|---:|---:|
| Highway 4, µS/cm | 250 / 6 | 83.83 | 36.26 | 38.01 | 120.34 | 14.84 |
| Bacon Island, µS/cm | 300 / 6 | 95.33 | 45.23 | 44.12 | 106.47 | 19.58 |
| Middle River, µS/cm | 250 / 6 | 15.21 | 18.23 | 16.71 | 17.57 | 27.97 |
| First Mallard FFFC1, PSU | 125 / 3 | 0.899 | 0.790 | 0.837 | 3.682 | 0.475 |

- At Highway 4 the modeled mean rose 47.32 µS/cm against a measured 5.89. At Bacon Island it rose 51.33 against 3.31. The mean explains 93% and 98% of the squared change errors. Inspect imported salt and freshwater exchange on the routes that replenish Old River.
- First Mallard went the other way. FFFC1 rose 0.266 PSU while Sturgeon lost 0.057. The conductivity record also rose while the model fell. Both signs persisted in all four main groups. The salinity results rest on two or three starts per group. Check the incoming salt through the marsh fork with simultaneous measurements before changing transport.
- Repeating the first cycle beat Sturgeon by over 5% in every main group on both clocks at 13 records. Keeping the mean did so at 11. All 13 repeat wins also beat DSM2 across these panels, but only DSJ, HOL and VCU beat holding throughout. The corresponding two for a fixed mean were DSJ and HOL. The overlap in targets prevents treating these as independent wins.
- Reject both as model changes. On those 29 primary sites, repeating the cycle raised the count against holding from 5 to 10 of 23, but lowered the count against DSM2 from 24 to 22 of 29. In the evening set it cut wins against DSM2 from 27 to 19 of 30. Middle River and Hunter Cut illustrate the danger of discarding later evolution.

## Reproduction

Use the two published paired archives and inventory files in `../scorecard_20261225/{thirtieth,thirtyfirst}` plus the latter's `audit.py`. The underlying replay control and releases are described in the thirtyfirst study. This analysis recomputes scores, without running new transport. Historical water inputs are shared. Matching rows verifies alignment, not input independence. The earlier audit checks both uncompressed ledgers, matching fields, publication cutoffs and 34 salt budgets. The largest unexplained salt fraction was 1.20 × 10⁻¹² or less. The selected column is `promoted`.

Run from this folder on Python 3.13.5, with assertions enabled.

```sh
python -B -m pytest -q -p no:cacheprovider test_saltdelta.py test_saltcycles.py
python -I -B saltdelta.py --check
python -I -B saltcycles.py --check
```

Omit `--check` to regenerate. Run in order. The later analysis verifies the earlier hashes before reading the ledger. `panels.json` contains input hashes, groups and win lists. In `stations.json.gz` open `lead/first/6-119` or `elapsed/first/6-119` then a station, then `level`, `6` or `25`. Unavailable panels retain counts. Sign agreement includes flat predictions as failures on nonzero observed changes. The amplitude ratio uses population standard deviations. `cycles.json.gz` contains source hashes and units alongside `scores`, `counts` and `stable`. Cycle comparisons have keys ending in 25, 50, 75 or pooled. Hour totals include descriptive cases. Only eligible sites count as wins. Compression bytes can depend on Python and zlib versions.

The offline Proxmox guest used one CPU per job with swap disabled. The first pass took 7 s with 220,827,648 bytes peak. The reproducibility pass including 167 regression and diagnostic checks took 12 s with 222,277,632 bytes peak. The follow-up including 14 diagnostic tests and a second calculation took 5 s with 221,192,192 bytes peak. The first code's list of input plans was restricted to the three original plans after registration of the two follow-ups. The scores and every earlier input checksum remained identical.
