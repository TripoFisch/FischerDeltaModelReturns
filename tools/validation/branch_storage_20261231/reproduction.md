# Flow between endpoints

The study observes already computed water states. It never writes an adjustment back to the channels. The geometry reader keeps the same virtual sections and their order as [the tidal network driver](../../../python/fdmr_plugins/tidal_network/__init__.py). The [transport state driver](../../../python/fdmr_plugins/transport/state.py) defines the step-weighted Sturgeon rates. The original reference in [the archive audit](../prospect_reference_20261231/plan.md) remains the instantaneous DSM2 rate.

Let Q₀ and Q₁ be the modeled flows into and out of the segment, both positive downstream. Let W be the integral of wetted width along the segment at the current instant and Wₓ its integral up to the instrument. Define w = Wₓ / W. Let D be the whole segment’s modeled storage increase divided by 300 seconds and Dₓ the corresponding rate upstream of the instrument. A positive D denotes accumulation. When water level rises uniformly in space and changes only slightly across one step, Dₓ is approximately wD.

| Projection | Flow at the instrument |
|---|---|
| Original length fraction x | (1 − x)Q₀ + xQ₁ |
| Width fraction w | (1 − w)Q₀ + wQ₁ |
| Two modeled water surfaces | Q₀ − Dₓ + w(Q₁ − Q₀ + D) |

Only the last projection uses a preceding level. The term Q₁ − Q₀ + D tests consistency of the inferred storage tendency with the endpoint rates. It would vanish for exact volume, matching temporal conventions and no lateral flux. Forcing it to zero would sacrifice an endpoint. We report it and distribute it by width. A small algebraic closure test after that distribution is a code check. It cannot show that the inferred volume itself was accurate. A large residual can come from nonuniform hydraulic gradients, interpolation of surface position or a different temporal convention. No local lateral discharge is inferred here.

## Reproduction

Use the previous [position controls](../steamboat_projection_20261231/plan.md) and the same six developmental starts. All sibling modules must be on the validation Python path.

1. Call `store_capture.py ARCHIVE_BASE REFERENCE SESSIONS OUT PRIVATE_STORAGE 10-18:original` and repeat for all six starts with original, paired and coupled. This calls the same projection functions with an extra model-state writer. It uses separate private output directories. Finish and check the station-position comparison as documented there.
2. Run `storage_flow.py ARCHIVE_BASE REFERENCE OUT PRIVATE_STORAGE`. It tests analytic integrals, one rise and one fall, a flow reversal and zero discharge. It locks a second smoothing sensitivity using 0.60 of the current archived channel rate and 0.40 of its preceding archived rate. The companion's original length interpolation uses the identical order of operations as the common archive audit.
3. Run `grade_storage.py PRIVATE LAB216 PRIVATE_STORAGE NEW_SCORE`. All model fields are hashed before opening the same measurement support. Move only the aggregate evidence into this study. Run `verify_storage.py`.
4. In the tables, length is the original operator at each location. The station-position tables retain the raw and mean-removed stage results. The new operators preserve all stage values exactly. The eight unaffected sites are recorded once, with their original support. Their results and the two affected sites are combined for the geographic comparisons. A favorable phase, sign or discharge result alone is insufficient.
