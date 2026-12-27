# Can a predicted tidal range add to the fishing calendar?

Registered December 27, 2026 UTC on ef376c39577853bb8c33d691f632f17e6943a254.
Conditional on the [tide driver check](tide.md). We already saw the
season and water temperature results. This is a further historical screen.
Retain the [Washington sample](weeks.md) exactly, including its two separate
species, first three August weeks, 2014–19 training, 2020–22 and 2023–25
later periods. Never pool Washington samples and Oregon estimates.
Keep 2026 aside. No current-season catches or future heights are inputs.

Use the predicted range in metres for each lead 1–14. Subtract the
training effort-weighted mean range within each calendar week. Regress
kept fish per 100 anglers on this centred range with a shared slope
and a separate intercept per week. Fit by weighted least squares with
reported anglers as weights on training dates only. Clamp negative
predictions at zero. Future effort enters scoring only. Compare with
the training-week rate and the flat August rate on common dates. No
slope tuning, alternate tide clocks or subsets after seeing outcomes.

Require at least 30 training dates and five per week, plus 20 later
dates per group per lead across two or more years. Score effort-weighted
RMSE for every lead and pooled in days 1, 2–5, 6–10, 11–14. Repeated
dates do not give independent evidence. Require at least 5% lower
error than both controls in every band on both splits, no lead losing
more than 5% to either control. Show both species and all losses.
A pass advances only to independent research. A failure ends this
proposal. The score tests a rate of fish kept, with no verified
competitor, local catch vintage or usable last-reading comparator.
