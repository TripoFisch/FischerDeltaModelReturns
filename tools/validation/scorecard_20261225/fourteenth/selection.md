# Decision before opening new observations

The [protocol](protocol.md) was recorded in b41e9e2 before the new runs. No candidate passed the existing-period checks. The empty [selection](frozen.json) means the reserve stays closed for both regions. The methods below identify diagnostic comparisons, with no change to the preferred historical models.

* Rotterdam's four-tide response, `cycle-4-17-20`, beat both February controls and met the five post-reopening tide checks. Pooled vertical-difference error and timing increased. The second complete trial, `stir200-4-17-20`, produced a smaller February deep error of 202.9 mg/L, but timing error reached 100.03 minutes and the vertical-difference error reached 447.99 mg/L. We show the simpler response with the smaller timing penalty.
* Benicia's `survey-1` represents the full sampled alignment without spatial smoothing. The main pulse, five-day deep error, tide partitions, daily bias and pooled deep and vertical-difference errors failed. The bridge-only alternative `pier-1` also weakened the pulse. It raised the 19-period deep error to 7,519 µS/cm.
* The storm comparison always uses the finest available grid for each storm, with the same depth-limited breaking ratio as the parent. No choice of resolution repairs the missing digital observations or the reversed crest heights.

The [experiment list](experiments.json) includes every partial and complete run. The development windows used for exploring sensitivities carry no claim of independent validation. The two February salt records and Hurricane Sandy were already known before this review.
