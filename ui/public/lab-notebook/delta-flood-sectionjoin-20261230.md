# Can one continuous rating protect ordinary flows without losing the flood split?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-sectionjoin-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Connecting the measured low channel to a flood reconstruction cut the error on ten earlier water levels from 24.18 to 14.06 cm. The intermediate and later mean errors increased.

## Question

After the stand-alone bed fit broke down in shallow water, does anchoring to measured low flow and conditioning the inferred channel shape on lower sections help?

## Method

Test two independent responses to the low-water failure under the same year exclusions. Join at the highest ordinary discharge and first observed parallel discharge. Separately force the reconstructed main bed to explain ordinary survey geometry as well as floods.

## Measured

Check split, stage and continuity at each endpoint, including early low, moderate and flood observations and quality strata. Reject nonmonotone joins.

## Results

A smooth reconstruction joined between the largest ordinary flow and the smallest paired measurement reduced split error from 22.78 to 11.27 m³/s. The three Good or Fair surveys improved from 18.61 to 4.81 m³/s.

The ten earlier level errors averaged 14.06 cm versus 24.18 for the previous join. Four low levels remained at 17.27 cm and the four high levels improved from 40.81 to 13.24 cm. The two intermediate readings worsened from 4.74 to 9.29 cm.

Across the 69 later sweeps with seasons omitted, level error rose from 13.99 to 14.38 cm. A separate fit using all single-section geometries under a flood resistance law missed by 1.91 m with smooth strips and 5.26 m with sparse strips.

## Physics

The low-channel and overflow regimes have distinct behavior. Changing the shape alone did not rescue a flood-derived conveyance multiplier in shallow water.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Keep the low-channel protection as a control. Do not adopt the connector. Test whether using a hydraulically inferred activation point can preserve the middle of the transition.

## Limitations

The first observed parallel survey need not mark the start of overflow. Assuming zero secondary flow below the largest single observation is a test scenario. The gap contains just two earlier observations and no paired earlier survey.

The later scores include repeat surveys within visits, and the observed total is an input. No forecast or direct stage-driven wetting validation was performed.

## Reproduction

Use the offline steps in tools/validation/delta_flood_sections_20261230/README.md. The replay requires the previously checked Woodland source responses and one-metre terrain cache. Six numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered after the unjoined bench comparison. The prior high-flow benefit and loss of accuracy at low flow motivated these controls.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All six result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-sectionjoin-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-sectionjoin-20261230.json)
