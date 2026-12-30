# Main channel and overflow in parallel

Use the [paired development cases](paired.md), same site and years.
Predict every split from the measured sum of component flows without the
test level. Main channel flow changed relatively little compared with
total flow. Estimate a local main-channel contribution using an apparent
Manning relation, Q^(3/5) linear in local water level, fitted on the other
paired visits. Also test an affine main flow. Estimate overflow from
a threshold relation Q^(1/p) linear in level with p = 3/2 for a broad
crest or 5/3 for shallow channel conveyance. Treat these as hypotheses,
not a surveyed crest. Fit both independently with nonnegative rising slopes.
Invert their sum by bisection at test discharge. Use the same stage reference
only as an explicit sensitivity. Report whether the implied thresholds
fall between the largest measured single-section level and the smallest
measured two-section level in training.

Compare a median training split fraction, a fixed measured main capacity,
and a two-slope alternative fitting main flow directly against total
discharge. A separate uncertainty check excludes the three Fair or Good
split dates from training, testing them together rather than treating a
random split as independent. Require at least three split dates in each
training set. Hold all measurements in the same October–September year
out together. Use absolute error for overflow flow and share on measured
paired visits. Test any implied overflow at single-section visits only as
a false-positive sensitivity, since missing overflow reports are not a
measured zero. Require lower errors in both quantities than capacity and
direct controls for the full and quality subsets. Retain every failure
including extrapolations or unidentifiable slopes. Do not change operations.
