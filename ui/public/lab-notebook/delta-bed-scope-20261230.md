# Can suspended sediment alone activate the full pollutant pathway on the map?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-bed-scope-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The map requested binding even in a run carrying suspended mud alone. It now checks for bed exchange before asking the model to bind a release.

## Question

Can a map release enter the sediment-bound pathway even when the published run omits settling and return from the bed?

## Method

Exercise current and candidate worker dispatch with manufactured reach metadata and known coefficient controls. Preserve native experiments with binding alone.

## Measured

Check the requested release type, displayed assumption and unchanged release inputs.

## Results

The earlier worker requested binding in all 33 coefficient cases, including all three with suspended concentration alone. It treated all 11 coefficient-free releases as ordinary tracers.

With the correction, all three coefficient paths still requested binding where the run provided both bed fields, a valid settling speed and channel width. The other 30 now use ordinary transport. Each replay made the same calls and retained the original channel, release time, mass, duration and parcel count.

Three interface tests passed, including a mixture of supported and unsupported release locations. Type and component checks found no errors or warnings.

## Physics

Mud in suspension and exchange with the bottom are different pieces of information.

## Prediction

No field forecast or protected days.

## Decision

Use the full pathway only where the run supports it. Label the dissolved approximation on the map, including mixed releases. Keep the numerical equilibrium law and native suspension-only controls unchanged.

## Limitations

This is an interface test with synthetic metadata. It checks which calculation is requested. The native engine can return a zero bound share even in a supported channel, for example when the concentration at release is missing.

Treating the whole pollutant as dissolved can overstate its dissolved fraction. The experiment establishes neither bed concentrations nor biological exposure. No water samples or live browser run were used.

## Reproduction

In a checkout with Node 22.17 or later run python tools/validation/delta_bed_scope_20261230/probe.py. Compare its output with after.json. Run the same probe in a disposable checkout at e5bba70e6a377b2476980e8db70cbaa292af2289 for before.json, copying only the probe there.

The harness assembles the worker insertion and replay branches into a temporary script with a recording engine. It calls four release variants in eleven settings twice. In ui run node --experimental-strip-types --test src/compute/sediment.test.ts to check the gate and display summary.

## Record history

- 2026-12-30 · Registered after code review and before testing worker decisions.
- 2026-12-30 · Recorded the unguarded dispatch first. After the change both rebuilds agreed for every case, and the saved call matrix replayed byte for byte.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-bed-scope-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-bed-scope-20261230.json)
