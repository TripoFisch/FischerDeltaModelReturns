# When can we trust a measured salt pulse?

The [previous experiment](../salt_front_replay_20261230/README.md)
improved the average by matching the spread of a modeled tide to one
previous measured tide. Several five-day errors grew by more than 5%.
Three follow-ups share a verifier to keep measurements, forecast times
and station weights consistent.

* **Rank transfer** takes the median shape over up to three 25-hour
  cycles, keeps only the shape they have in common or slides the rank
  calculation through the changing tide. All three need two eligible
  cycles, including the most recent.
* **[Level transfer](../salt_level_transfer_20261230/plan.json)** changes
  only the opening level. Passage uses the smaller consistent movement
  before and after issue. Spread subtracts a typical recent daily movement
  when there are at least three valid adjacent differences. Overlap discounts
  the portion of the mismatch explained by overlapping ranges.
* **[Phase trust](../salt_phase_trust_20261230/plan.json)** restricts the
  common shape to times when modeled and measured waves line up. Coherent
  uses the median squared positive correlation. Projection uses the
  smallest fraction supported by past residuals. Continuous combines the
  correlation with sliding 25-hour ranks and reduces the change when
  the modeled tide weakens. The uniform level shift stays in place.

## Reading the evidence

The first two report columns after the count are the uniform correction
and original rank estimate. Then come median, common and moving for rank
transfer, or passage, spread and overlap for level transfer. Phase trust
adds common, coherent, projection and continuous in that order.
Numbers give RMSE/MAE in µS/cm followed in parentheses by the number of
losses above 5% relative to uniform and the number of improved dates.
Paired estimates average hydraulic and station concentrations before
scoring. Each station and start with at least 80% measurement coverage
counts once. A day can have different support from the full period.
The last day on November 19 has 80 slots.

QUAL rows begin with DSM2 and give paired alternatives in report order.
Each entry gives error and number of wins against QUAL. Seven sites have
earlier matches. The core excludes Port Chicago and Prisoners Point.
The earlier group covers October 3 and 18 and November 2. Transfer covers
August 19, September 3 and November 19. All dates have been seen in other
work. Conditional replays cannot establish live forecast accuracy.

In groups.json omission ranges give changes in mean RMSE after dropping
one site or date at a time. Negative favors the alternative. Variation in
receipts.json is the mean absolute quarter-hour step. Seams measures
the same quantity at fixed 100-quarter transitions. Level changes and
phase weights follow the original ordered station list. Phase weights are
triples of zero-based station index, coherence and projection.

## Reproduction

Use the [delivery setup](../salt_delivery_20261230/README.md) with the
six original training histories and model fields in the tide-memory form
directory. Set L to a private scratch root. Predictors accept only listed
inputs and reproduce the previous locked fields. The grader verifies each
prediction receipt before opening observations. The daily check also
verifies the common curve exactly.

```sh
SR=tools/validation/salt_rank_transfer_20261230
SE=tools/validation/salt_level_transfer_20261230
SG=tools/validation/salt_phase_trust_20261230
SF=tools/validation/salt_front_replay_20261230
export PYTHONPATH="$PWD/$SG:$PWD/$SR:$PWD/$SE:$PWD/$SF:$PYTHONPATH"
mkdir -p "$L/salt"/{rank2,level2,phase2}
python -m pytest -q "$SG/test_phase_trust.py" "$SR/test_transfer.py" "$SF/test_front.py" "$SALT/test_delivery.py"
for family in rank level phase; do
dir="tools/validation/salt_"$family"_transfer_20261230"
if test "$family" = phase; then dir="$SG";fi
folder="$L/salt/$family"2
python "$SR/prepare_transfer.py" "$family" "$folder"
cmp "$folder/receipts.json" "$dir/receipts.json"
python "$SR/grade_transfer.py" "$family" "$folder" >"$folder/report.txt"
for f in dense.csv groups.json qual.csv report.txt; do cmp "$dir/$f" "$folder/$f"; done
done
python "$SG/daily_phase.py" "$L/salt/phase2" "$L/salt/rank2" >"$L/salt/phase2/daily.txt"
for f in daily.csv daily.txt; do cmp "$SG/$f" "$L/salt/phase2/$f";done
```

The 19 tests cover conflicting observations, flat water, partial days,
gaps, sign changes, site exclusions and data cutoffs. Every saved
prediction and score repeated in separate scratch directories.
