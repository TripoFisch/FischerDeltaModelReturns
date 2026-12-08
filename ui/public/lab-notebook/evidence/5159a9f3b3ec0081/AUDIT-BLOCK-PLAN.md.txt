# Independent native block audit

Declared before examining native block experiment outcomes. This supplement
checks the 12 closed-mode and 16 finite-owner dye cases in `PLAN.md`; it does
not change their physics, inputs, tolerances, or failure policy.

The auditor imports neither producer nor numerical solver. It accepts four
explicit directories: mode/default, mode/midpoint, dye/default, dye/midpoint.
Each must contain the exact declared cohort with unique identities. Missing,
extra, incomplete, refused, nonfinite, or malformed cases remain visible and
fail admission. Valid prefixes are audited even when a later advance refuses.
Refusal records must report unchanged native state, configuration, and audit.
Output is read-only by default; an optional receipt must be a new file.

## Closed channel reference

Independently diagonalize the declared uniform closed chain using its discrete
cosine modes and analytic frequencies `2 sqrt(g H)/dx sin(k pi/(2 N))`.
Use actual retained initial levels (checking the declared highest-mode initial
condition), zero initial velocity, and exact retained clocks. Integrating those
modes gives signed internal face velocity. Reconstruct every reference field,
weighted state error, and energy from raw arrays. Closed boundary velocity is
zero. Check finite wet state, shapes, strict clocks, and original graph recipe.
Report every mode's errors and energy drift for both methods; these are not
post hoc improvement gates. The default includes nonlinear terms and thus
does not isolate a time-integrator comparison. Reference/metric comparison uses
`1e-10 + 1e-9 abs(reference)`; exact clocks and cohort identities are not fuzzy.

## Inventories and reciprocal ports

For every accepted exchange and each of water, salt, and dye, reconstruct:
channel inventory change from gross inward minus outward port amounts; each
finite owner's inventory change from its external addition and reciprocal port
amounts; and the combined system change from external additions alone. Check
the native totals against raw cell inventories. Use the existing owner/native
closure tolerance `1e-7 + 1e-10 max(abs(before), abs(after), gross transfer)`;
report actual absolute residuals in m3, psu m3, and kg separately. Reconstruct
the prescribed external water sinusoid and its donor concentrations from raw
owner states. All raw inventories and gross ports must be finite/nonnegative,
and all water inventories strictly positive. Do not infer a cellwise integrated
water budget from the final instantaneous face flow.

Check homogeneous 30 psu and constant-dye controls cell by cell and owner by
owner as mass = concentration times volume, using `1e-7 + 1e-10 abs(expected)`
for salt and `1e-12 + 1e-10 abs(expected)` for dye. Zero-dye inventories and
all dye transfers must be exactly zero. Check initial physical inventories,
the declared 100 kg central-quarter release, all accepted coupling residuals
against the unchanged four tolerances, and retained safeguards/retraction
counts. Check candidate accepted clocks, fixed budget, gross/signed face-water
identity and port-water agreement from retained native audits when available.

## Paired comparisons and scope

Use exact common output times only, with explicit coverage. Retain every
declared default/candidate pair and all within-method dt/dx comparisons among
the five primary tide cases. Compare per-owner aggregate histories and
cumulative per-port/per-direction amounts separately for water, salt, dye,
with units and signed final/mean, RMS, and absolute maximum differences. Raw
cell fields are compared only for identical cell layouts. There is no gain
heuristic, inferred physical-depth mapping, or selection of favorable times.

For zero-dye versus 100 kg runs, report hydraulic equality, signed differences,
iteration counts, and the actual accepted boundary residuals. The unchanged
owner iteration includes dye in its stopping criterion, so coupled hydraulic
bitwise identity is not an admission gate. Direct native dye independence is
a separate hard binding/unit-test requirement. All zero-dye amounts remain
hard zero. Gross recrossings are not unique parcels, and greater export is not
an accuracy result without an independent transport truth.

Tests must reject altered reference signs, missing/duplicate clocks/cohorts,
nonfinite values, nonreciprocal owner/port transfers, changed forcing,
negative inventories, constant/zero dye violations, and false completion or
rollback claims. No experiment outcomes are needed to construct these tests.
