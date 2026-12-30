# Can resampling the fixed hydraulic surface onto actual Landsat pixels explain part of the 6 April mismatch?

Use only the same three open March and April Landsat dates, fixed alternating tile fits and unchanged fine common surface, volumes, terrain mask and 2.1.4 coordinates. At each 30 m Landsat pixel, test first its centre on the survey and separately a majority vote over active terrain sample centres within that pixel. Require a supported centre and at least half of terrain samples on modeled ground. Retain the ordinary whole-cell result where any clear pixel lacks both kinds of support. Report the common supported subset separately.

Compare against the same measured cell labels using the actual cloud exclusions and strict majority, plus the earlier stricter observed label stress. Separate the cloud effect by repeating the resampling with all pixels for model labels only. Never treat an obscured pixel as observed dry land.

Reproduce all measured cell labels, masks and original errors before scoring. Record both spatial halves, unsupported cases, missed and excess marks, gains and losses on 21 March, 6 April and 22 April. Require fewer primary errors on intermediate 6 April in both directions with no pooled losses at either endpoint or under the earlier 90 percent sensitivity. Hold volume constant and make no hydraulic or map change. No forecast or protected period.

Use the [frozen volumes](results.json) and earlier [event receipts](../new_hope_events_20261230/verification.json). Keep the same scene and terrain hashes. Verify the earlier event control before independent resampling.
