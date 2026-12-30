# Does the terrain narrowing reproduce surveyed overflow widths?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-openingwidth-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The narrowest-row estimate overstated the evidence for a usable passage. Six of seven measured overflow widths exceeded the available western profile.

## Question

Can a measured rise above the inferred opening predict active overflow width using one-metre elevations at a real terrain bottleneck?

## Method

Locate the first obstruction on a north-to-south path, test the stage-dependent aggregate aperture and compare with held-season measured widths. Include relative ground, nominal gauge-line and constant-width controls.

## Measured

Assess location and width by survey, sensitivity to opening uncertainty and aperture, and the risk that a low terrain feature is a product artifact rather than a road crest.

## Results

Every row in the nominal 600 m traverse offered room at the 3.89 m level, while a connected 30 m strip needed 7.05 m. A single row could not locate the obstruction.

Using observed local stage change above the other-years opening, the 30 and 60 m controls missed by 799 and 745 m on average. The training median missed by 664 m. Adding 10 cm still left 708 m error for the 60 m control.

Only the 969 m measurement, rated Poor, lay inside the nominal 1,310 m sample. The 60 m threshold missed that width by 16 m. The narrower sample contained no fully supported measurement.

## Physics

Separate wetted columns can sum to a large width even when they are disconnected. A ridge or lateral break may dictate connectivity. A count of wet columns cannot determine the active hydraulic aperture.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Reject the transverse count as an overflow-width estimate. Inspect the contacts necessary for the connected path.

## Limitations

The observed local stage is supplied. The stage increments are scenarios relative to model-derived openings. Absolute terrain and gauge datums were kept separate.

A truncated domain makes whole-width validation underdetermined. The one in-range survey cannot support a transferable conclusion.

## Reproduction

Use the offline steps in tools/validation/delta_flood_thresholds_20261230/README.md. The replay requires the previously checked Woodland imagery, terrain, mapping and daily discharge caches. Seven numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered after finding an abrupt change in broad traversability between 300 and 600 m crossing lengths. No obstruction location or stage-dependent width had been measured.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All seven result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-openingwidth-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-openingwidth-20261230.json)
