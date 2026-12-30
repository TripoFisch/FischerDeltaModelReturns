# Could a separately operated gate be mistaken for this channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-wiring-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The lower mapped channel follows the independently named Tule Canal. The site has one flow source and no verified local gate schedule.

## Question

Do current reach wiring, mapped flow paths and dated controls support any local gate operation or double-counted inflow?

## Method

Read only the existing region configuration, active channel metadata, reaches, upstream and downstream flow roles and the gauge position. Check the official flow features and standing water polygons on the established reach. Project the stored start of the modeled line, gauge, official point, and mapped canal into the same horizontal grid. Compare along-channel location and any left or right offsets. Verify the model version and source files by checksum.

Inspect existing static public structure and channel records for named gates, weirs, culverts and regulation attributes inside the optical footprint. Do not infer historical operation from static presence. Look specifically for whether a controlled flow joins above or below this station and whether it would already be measured in the total. No new station archives, operation dates, assumed pump rates or changes to any inflow.

## Measured

Report horizontal offsets against 10 and 30 m sensor footprints, the operating evidence actually available, flow handoff semantics and what would need independent confirmation. Only consider a new boundary where a measured simultaneous operation or distinct measured external flow is verified in this window.

## Results

The federal station is 23.21 m from the named canal line and 28.58 m from the modeled line. The model covers about 993 m of the 2,014 m named segment in this frame.

The maximum separation among 101 points along the lower overlap was below 5 cm. Centerline agreement does not establish the flowing width at a given stage.

The documented Woodland input already includes water from Fremont Weir and Cache Creek. Sacramento Weir enters downstream. The local features supplied no dated gate records.

## Physics

Adding upstream contributions again at the modeled mouth would risk counting water twice. Parcel links do not necessarily add hydraulic inflow.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the existing discharge input. Seek simultaneous levels at structures or actual gate histories before prescribing new operating states.

## Limitations

Configuration comments may be incomplete and survey coordinates can be on the bank. Static structure data are neither operational instructions nor evidence of a sluice opening.

The checked layers are not a complete inventory of drainage structures. Gauge placement and lower-reach conveyance remain uncertain.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:03:40.452568+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-wiring-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-wiring-20261230.json)
