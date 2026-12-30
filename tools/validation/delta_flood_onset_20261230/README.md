# Which side of the road did the flood take?

At Yolo Bypass near Woodland, seven field measurements describe water
passing the main bridge and an overflow route at the same time. Reading
one of the two rows conceals part of the flow. On 11 January 2023 the two
components were 18,200 and 18,400 cubic feet per second, exactly matching
the station total of 36,600 when added. These are field observations.
None of the comparisons below is an issued forecast.

## The data path

Query only the project channel-development years 2015–2023 at USGS
11453000. Under the twelve-year channel_hinge protocol on 30 December
2026 the last two years are set aside. They were left alone. The older
ten sections come from the previous boundary study. A water year starts
on 1 October in Pacific local time. The label 2024 here means October
through December 2023 only.

The [USGS channel collection](https://api.waterdata.usgs.gov/ogcapi/v0/collections/channel-measurements)
and [field visits](https://api.waterdata.usgs.gov/ogcapi/v0/collections/field-measurements)
gave 76 section rows, 69 discharge and level readings each and 66 visit
identifiers. Three visits contain separate sweeps at different times.
Pair by exact identifier and timestamp and preserve the measurement
number. Converted quantities use metres, m², m³/s and m/s with
0.3048 m per foot. Station height is on a local gauge reference. The
laboratory comparison does not require converting that height into
NAVD88. No site-wide datum stability is established.

1. [Initial plan](onset.md), [source checks](inputs.json) and
   [single results](onset.json). Fit on the earlier ten visits only.
   The current fitter is the code as used here, refitted on those ten,
   not the running website model. Fifty-eight single visits have positive
   speed. The four reported zero speeds are separately retained. No
   single-channel test measurement exceeded the width threshold.
2. [Ingest experiment](simultaneous.md) and [replay](collision.json).
   Instantiate the original adapter offline with one recorded response
   and an in-memory Store. Reversing response order changes the last
   component saved at all seven timestamps. A study-only diagnostic
   combines explicit main/overflow pairs after metadata and field flow
   checks. It is intentionally limited to documented local names.
   An operational implementation would need durable component identity
   and uncertain mappings preserved separately. A summed parallel width
   is a proxy. Four out of seven pairs have different reported offsets.
3. [Combined protocol](paired.md) and [combined results](paired.json).
   Score total flow divided by summed section area for these seven cases.
   Composite velocity is a consistency target derived from the recorded
   data. Single-section velocity remains the reported value.
4. [Precision test](roundoff.md) and [sensitivity](precision.json).
   The centre test allows 2% disagreement. The allowance test adds
   half a printed speed unit times area. These are arithmetic diagnostics,
   not instrument specifications. The three velocity scores use point error,
   distance outside the speed interval and error against Q/A respectively.

## What the model comparisons mean

[Bounded controls](bounded.md) and [water-year exclusions](bounded.json)
use only the added years, holding out a whole water year for every test.
Every approach sees the same dates. The native fit uses one original
component, the reverse component, or the checked combination. The cap
clips fitted width only. Raw uses flow interpolation in log coordinates.
Pooled merges adjacent decreasing width or area values with equal weight
per visit. Cubic uses a monotone Hermite interpolant. Width saturates at
the measured endpoints. Outside the measured range area is constant at
the low end and grows with the 3/5 power of discharge above. Other controls
ramp the second branch across the unobserved gap before both carry flow.
Score vectors always order width, area and speed. Absolute and absolute
natural-log ratio errors give equal weight to each measured sweep.
Classification uses the earlier gap at 249.27 m, never a physical levee
height. The 65 scores mix 58 single sweeps with seven paired sweeps.
Poor is the field agency's rating. The reliable group in the data means
Good or Fair, without an inferred numerical uncertainty.

[Parallel laws](overflow.md) and [flow splits](division.json) use only the
reported sum of the channels to predict withheld branch flow. Positive
powers of a common local water height above independent offsets represent
main flow and overflow. Fit transformed discharge linearly against local
level. Sum the two flows and invert by bisection. Crest uses 3/2, open
uses 5/3, linear uses 1. Direct fits main flow as an affine function of
total flow, clipping it to the available discharge. The quality trial holds
the Good and Fair pairs out together. No branch was actually measured as
zero on the single-section days.

The [older waterline check](waterline.md) and [scores](waterline.json)
evaluate only stage and aggregate flow in previously studied winters.
Stage errors use channel then station flow. Inverse flow errors use the
reported local level and shifts of minus and plus 0.10 m. A separate
[continuous join](rating.md) and [results](rating.json) test a lower
channel law that preserves the high-flow prediction. The lower log
interpolation pools nonmonotone log heights and anchors them to the
inferred overflow level. Its sensitivity to gauge zero and changing
cross sections precludes automatic transfer to another gauge.

## Reproduction

Use the Python and native project environment from the research
checkpoint 9b0e5934f, or an equivalent build with the exact input code
digests. Keep that source available when testing later adapter changes.
From the project root, with the native extension installed, set CACHE and
OUT to separate empty absolute directories outside the repository.
The first command retrieves only public records. The verification runs
offline. Responses, including metadata and feature ordering, can change.
Exact reproduction requires the preserved public response files on the
research guest. No production databases or private gauge stores are used.

```sh
D=tools/validation/delta_flood_onset_20261230
export PYTHONPATH="python:tools/validation/delta_flood_boundary_20261230:tools/validation/delta_flood_drainage_20261230:tools/validation/delta_flood_lift_20261230:$PYTHONPATH"
python "$D/discharge.py" "$CACHE"
python "$D/verify.py" "$CACHE" "$OUT"
```

The [verification manifest](verified.json) covers code and numerical
outputs. No adapter, calibration, routing or live field settings changed.
