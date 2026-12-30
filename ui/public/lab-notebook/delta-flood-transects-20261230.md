# Can a wider terrain section recover the missing flood width?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-transects-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Seven-kilometre cuts captured high ground on both sides of Woodland. Counting every low patch also counted water beyond those high banks.

## Question

Do transects spanning both apparent banks close the width deficit and resolve a controlling ridge?

## Method

Sample at least six kilometres across the gauge, earlier downstream contact and repeated upstream and downstream offsets, reversing location and testing oblique sections. Test lateral containment and cross-grid agreement separately.

## Measured

Report sides and scale of closure, measured-area width error, edges and hydro-flattened support, including older visits and later aligned pairs.

## Results

On the gauge line, the western terrain maximum was about 2.52 km west and the eastern maximum 1.38 km east. About 2,220 m of the sampled line rounded to the known 3.89 m flattened elevation. Just 175 m south, only 60 m did.

At supplied area, the ten earlier widths missed by 1,981 m on the raw wider raster and 747 m after the provisional channel cut. Three wider profiles still had a wet edge with the cut. The 2.8 km crop missed by 247 m but had six wet edges.

At three later offset-aligned pairs the wider cut missed by 618 m. The same cut at the downstream contact missed by 309 m but reached an edge on all three. The nominal wide cut reached no edge in these three cases.

## Physics

Widening the sample can include depressions outside the actual crossing. A seemingly smaller width error in a narrow window can be an artifact of clipping.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Do not use a wider unbounded fill. Test whether the highest shoulders actually isolate a plausible floodway.

## Limitations

Area was supplied from the survey. Some water at the edge can be isolated from the gauge. The older seven unlocated visits use a gauge-position scenario.

The wider grid and fine crop may share underlying observations. At 175 m south their mean absolute height difference over the overlap was about 44 cm.

## Reproduction

Use the offline steps in tools/validation/delta_flood_transects_20261230/README.md. The replay requires the previously checked Woodland field, terrain and map caches. Eight numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered before cutting wider profiles or inferring edges. Earlier 1,310 m western widths were truncated.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All eight result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-transects-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-transects-20261230.json)
