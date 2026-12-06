# Operational selection of the experimental scalar scheme

The existing research selector can remain available. Selecting it in a regional
run needs further accuracy evidence; the current default should remain donor
cell. The 96 manufactured groups establish reduced error for prescribed wet
carriers. The 94 coupled runs establish accounting and declared numerical
behavior, not measured salinity/current skill.

## Remaining risks

- **Moving geometry and time order.** Reconstruction integrates a bounded linear
  concentration in the donor's current water-volume coordinate. The accepted
  water, hydraulic step and subsequent vertical exchanges are unchanged. A
  higher-order claim for changing layer areas or the complete split model has
  not been established. Conservation and constant-concentration tests are
  necessary invariants, not that accuracy proof.
- **Ports and junctions.** Port-adjacent donors, ambiguous topology, neighboring
  junctions and dry stencils deliberately fall back. In short domains those
  cells can dominate the answer. Boundary profile/time averaging and geographic
  layer correspondence remain separate operators; sharper interior transport
  does not repair them. All configured nonzero horizontal dispersion currently
  selects the original horizontal path, even at instantaneous zero flow.
- **Salt feedback.** Independent salt/dye slopes preserve native dye passivity
  with identical boundary inputs. Changed salt can legitimately alter density
  forcing: coupled velocity differences reached 0.370 m/s without an external
  accuracy reference. The unchanged 125 m/30 s hydraulic anomaly remains.
  Sharper retention alone cannot be called improved coupled mixing.
- **Iteration coupling.** Dye participates in the coupled stopping condition.
  The ten zero-dye comparisons had identical hydraulic fields but some iteration
  counts differed. General whole-coupler bitwise passivity is not proved.
- **Precision and provenance.** Tiny inventories use an absolute floating-point
  closure tolerance, not a relative guarantee. A future run/cache/publication
  must identify selector, binary, boundary operator and fallback fractions.
  Save/restore/fork preserve the selector; no disk-restart contract is claimed.
- **Cost.** Warmed channel fixtures measured about 1–2% default overhead and
  39–44% opt-in cost through the public API. Junction samples were noisy. The
  implementation allocates per-scalar partition arrays and revisits topology;
  any later cache/optimization needs identical candidate-state and ledger
  witnesses, not just default parity. No optimization is proposed for this release.

## Concrete next experiments, to freeze before execution

1. **Moving-water manufactured accuracy.** Use the actual scalar kernel with
   prescribed conservative carrier u(x,t)=lambda(t)x and layer area
   A(t)=A0 exp(-integral lambda dt). Continuity then has no invented source, and
   C(x,t)=C0(x exp(-integral lambda dt)) supplies exact cell averages. Include
   nonuniform cell lengths, expansion/contraction reversal and both outgoing
   faces. Refine space and time separately; retain all errors/fallbacks. This
   tests moving geometry without pretending that prescribed flow validates
   momentum. Document exact versus native-interpolated boundary averaging as
   separate operator controls.
2. **Open-port passage and reversal.** Carry smooth and discontinuous profiles
   across both ends using prescribed incoming concentration and exact transport
   references. Include opposing layers through the shared production kernel;
   Flow boundaries alone cannot manufacture multilayer counterflow. Report
   interior, port-fallback and complete-domain errors on identical support.
   Preserve full gross in/out water, salt and dye amounts and owner reciprocity.
3. **Density-feedback accuracy after hydraulic stability gates.** Freeze a
   homogeneous passivity control and stratified front/wedge cases with separate
   grid, native-step and exchange-step refinements. Keep the old scheduler
   anomaly visible; do not combine a scalar and hydraulic change into one
   claimed improvement. Use a defensible independent reference or laboratory
   observation before judging front sharpness/retention as accurate.
4. **Observation-supported shadow selection.** Only after matched port levels,
   salinity/temperature, physical layer support and clock/vector/averaging
   contracts are available, freeze a held-out comparison of both selectors.
   Existing conditional Gate current diagnostics do not by themselves validate
   a new scalar closure. Report every transect/depth harm and all unsupported
   observations; no gain tuning on that comparison.

Implementation references in the reviewed source: `crates/fdmr-math/src/layered/scalar_transport.rs`
(eligibility/partitions), `layered.rs` (accepted water and vertical ordering),
`crates/fdmr-py/src/lib.rs` (selector/audit continuation), and
`tools/validation/gate_transport_candidate/{RESULTS.md,plan-coupled.json}`.
This is a read-only risk assessment and proposed future work. It records no
new matrix or regional-default change.

Reviewed alongside native source `dc053fe2658049ec5e2a088f21dad03d657542bd`;
see the [Bay–Gate–coast design](gate-strait-coast.md) and
[separate native hydraulic proposal](gate-midpoint-native-next.md).
