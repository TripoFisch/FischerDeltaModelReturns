# Are old detection rates distorting the season?

Registered December 27, 2026 UTC on 714714e4ad1587cd01b1d2a3422587ff30f2db25.
The [training years](calendar.md) led to far too many expected large
striped bass encounters in both later periods. Test the **age of the
overall rate** without changing the shared seasonal pattern. The same
surveys and periods have been inspected. This is a follow-up diagnosis,
with no claim of untouched evaluation data. No model or map changes.

Use exactly the [aggregate inputs](calendar-inputs.json), size class,
exclusions, conditional survey task, gear split and two evaluation
decades from the calendar study. At all 1–14 day leads for target
year Y, train on Y−11 through Y−2 inclusive. One calendar year is
skipped so even December issues for January use old information.
Repeat with one more year skipped (Y−12 through Y−3). Survey publication
and subsequent revisions remain uncertain. Exclude a method with no
training samples. Report coverage and omission counts. Keep the same
last-observation diagnostic separate, and no competitor or catch claims.

Use each survey and method's new constant rate. Apply the common
1980–2004 calendar shape unchanged, normalizing to this new rate
over training exposure by month. Compare with the old shared and local
calendars and with the new constant rate alone. Report expected and
observed detections, Brier score, log loss and ranking, errors by year,
and sensitivity to omitting any one evaluation year. Also check one
fractional-count exclusion using the earlier definition, including
training, without refitting in response to the result.

Judge two questions separately. To conclude that updating the rate helped,
require lower Brier and log loss than both old calendars, smaller absolute
error in total predicted detections, and no increase in log loss against
either old calendar in any leave-one-year-out or fractional check.
To recommend a forward field test also require beating the new constant
on Brier and log loss and predicted counts within 25% of actual.
Each condition applies to each survey and decade and both reporting
assumptions. Require at least 95% of eligible samples covered and
20 positives on 15 dates throughout. Report failures and stop.
