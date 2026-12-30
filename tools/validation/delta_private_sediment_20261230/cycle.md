# Follow-up at the published cycle boundary

The first check demonstrated that generated station comparisons passed through the cycle assembler. Defer the broader idea of moving the private diagnostic to another folder. Test a narrower control at the boundary shared by all versions, including cached outputs written by older solvers. Leave regional configuration, numerical model, solver folders, schedules and file write locations untouched.

Use the same synthetic default and alternate reach payloads in test_versions. Check both public indexes and all descendant files, and verify both original source directories still have their station files and links. Remove only sediment-pairs.json, its metadata link and the nested point-sample summary when composing a public cycle. Require the original issue times, sediment layer, ordinary diagnostics and independent solver publication tests to pass. Preserve source arrays, optional research outputs and preexisting cycles. Reject on any failed control. This control covers cycle assembly only. No current runner, forecast archive, credentials or station data are read.

## Additional route found during review

After the two primary paths passed, trace the separately written shadow.json. The private solver also serializes transport diagnostics through this summary. Before checking it, add an independent tag to the generated summary and require it to be stripped in each version while the source tag, public transport budget, forecast files and unrelated summary fields remain. A damaged optional summary must stay unpublished and must not block the normal reach. Never rewrite a file in place through its hard link.
