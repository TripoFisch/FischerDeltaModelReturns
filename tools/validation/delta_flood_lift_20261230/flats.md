# Tie breaking on a flattened surface

Follow the [spill test](spill.md). The modern bed has many equal centimetre
values. Use only the six previously matched scenes for January to May of the
three winters. Preserve both cloud masks. Break one-centimetre height ties
by decreasing observed wet frequency from other years only. Compare with
arbitrary tie direction, cross-year frequency without elevation constraints,
and the finer upstream-western spill. Keep predicted area from the existing
three-day retention calculation. Do not fit optical thresholds or overwrite
terrain. Require improved placement across two buffers and all labels
before carrying forward a candidate. Check dates and both sides separately.

Get Landsat 5 green, near infrared and first shortwave infrared surface
reflectance. Test green above shortwave infrared and, separately, green
above near infrared with positive denominator. Exclude missing or saturated
measurements on joint support. Use the same QA-derived predictions on
all three references. Report agreement and disputed cells and preserve
the near-zero or missing measurements as unknown. The two checks share
the sensor, scene and atmospheric correction. Neither is ground truth.
No transfer of historical footprints into live hydraulics.
