# Can subcritical motion explain the branch split without invoking a free crest?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-speedlaw-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Treating the two branches differently helped some measures. No depth law passed the tests across every omitted season.

## Question

Do measured-speed and depth-based alternatives to the broad-crest control improve water levels and branch flow in unseen seasons?

## Method

At the same fitted smooth and rectangular beds, integrate the first, three-halves and five-thirds powers of submerged depth separately per arm. Fix each multiplier by the other-year median flow ratio. Score all arm combinations.

## Measured

Report depth, width, split, station error, water conservation, aligned, quality and omitted-year sensitivity. Reject isolated gains.

## Results

With smooth beds and a constant local speed on each path, stage error was 7.03 cm and split error 13.89 m³/s. The original two-path law missed by 7.44 cm and 22.78 m³/s. The stronger smooth-strip control missed by 11.13 cm and 11.64 m³/s.

A wide-channel resistance law in the main channel and constant Froude scaling for overflow reduced the smooth control errors to 9.51 cm and 11.55 m³/s. This small mean gain did not persist in every held season.

Across two geometries and nine exponent combinations each, no variant improved both measures without an adverse result in a season or on higher-rated visits.

## Physics

A depth exponent encodes how velocity changes as the section fills. The observations permit different branch responses, but the limited evidence does not select one portable law.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Keep the comparison in the notebook. Do not change the solver or calibrate a local exponent to this group.

## Limitations

All coefficients come from ratios fitted on other years at the same site. Only four water years contained paired visits, and some folds contained just one test survey.

The same training geometry underlies multiple alternatives. A lower average after testing many variants does not establish a repeatable gain.

## Reproduction

Use the offline steps in tools/validation/delta_flood_transects_20261230/README.md. The replay requires the previously checked Woodland field, terrain and map caches. Eight numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered after observing subcritical mean velocities and failed free-overflow and recovered-energy trials. The alternate exponents had not been evaluated on these reconstructed beds.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All eight result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-speedlaw-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-speedlaw-20261230.json)
