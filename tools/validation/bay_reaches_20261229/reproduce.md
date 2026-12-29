# Replaying the Sherman Lake experiments

The work is isolated from operations. Dates, inclusion rules, protected periods, adverse checks and decisions are in each dated notebook entry. A later comparison on the same dates is still a development comparison.

## Source and environment

Use the Sturgeon release and archived research helpers described in [the prior instructions](../bay_hybrid_20261228/reproduce.md), including the guarded initialization and the original unmodified research extension. The notebook checkpoint is `77abf861202e78b6f000d43388e07ed8bcef8e7f`. Where a study depends on an unreleased helper, restore it to a disposable checkout as described in the earlier receipts. Rebuild the six original case caches in private scratch before starting. Only use caches you have just generated and checked. Historical driving data may use later information and cannot demonstrate issued forecast skill.

Use the preceding paths with `SS` still pointing at the prior hybrid helpers. Here `ROOT` is the checkout, `RESEARCH` the parent workspace, and `POOL` the read-only package root. Use a separate scratch directory per study. Keep native and Python numerical threads at one per worker.

```sh
export BAY="$ROOT/tools/validation/bay_reaches_20261229"
export SCR="$RESEARCH/build/bay"
export PYTHONPATH="$BAY:$PYTHONPATH"
export CASES="aug19 sep03 oct03 oct18 nov02 nov19"
mkdir -p "$SCR"
cd "$BAY"
```

## Imagery and elevation

Archive hashes for the DWR grid `input/dem.zip` and the network export `input/extract.zip` are respectively `6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a` and `f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b`. Use the 2025-03-12 10 m Delta grid. Elevations and displayed bottoms are descriptive, with no assumed datum conversion or modeled depth from the scene color.

Run `python -B satellite.py` and `python -B aerial.py` with public data access and without private package access. Then run `python -B habitat.py` offline. See [scene identities, band window hashes, transforms and all route counts](habitat.json). Earth Search marks the chosen [Copernicus Sentinel-2 L2A COGs](https://registry.opendata.aws/sentinel-2-l2a-cogs/) as already offset-adjusted. The green and near infrared normalized difference therefore uses their common numeric scale directly. Reapplying the metadata offset would push most dark pixels below zero. Band zero, missing coverage and invalid quality pixels are excluded. Compare positive index, greater than 0.2, and scene classifier water. Require agreement across both scenes for each indicator. Image service output and catalogs can change. The aerial images are for visual inspection only and are not used to infer survey coordinates. Raw images are not included here.

The [state response sheet](https://filelib.wildlife.ca.gov/Public/OSPR/WebMapping/ACP/dfg_ospr_acp2/pdfs/sensitive_sites/Archive_CompleteBackup_12282022/2-786-A.pdf) and the aerial views suggest three mouths north of the island. Only two explicit model links enter that side. These can be effective branches combining physical features. [Field work in 1998](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/deltaflow/docs/exhibits/ccwd/spprt_docs/ccwd_burau_etal_1999.pdf) motivates checking net southward exchange separately from the large reversing flows. The old observations do not define a target for 2026.

## Water ledger and labels

```sh
python -B sherman.py
for c in $CASES; do python -B labels.py "$c"; done
```

Water is positive entering the ten-reach domain in `*-faces.npz`. In [the transfer report](pumping.json), the upper ports are positive toward the San Joaquin, the lower ports positive out into it and the cross connection positive toward Broad Slough. Threemile is positive toward the San Joaquin at its southern face. Ebb and flood depend on the instantaneous main-river proxy identified in each row. The Broad Slough route has a separate ledger. The model can simulate return flow there at the same time as southward transfer in the eastern route.

For source labels, project the saved single-precision integrated faces to the nearest compatible local water ledger. This adjustment is restricted to the label diagnostic and has no effect on water or salinity scores. The last-entry label expires at its first outward crossing. The three resolutions in each label report are one compartment per reach, the model grid and twice that grid. These are passive first-order transport tests without explicit dispersion. The distance traveled and the residual mixing in a reach remain resolution dependent. No crossing here establishes delivery to the south-bank intake.

## Salinity and hydraulic trials

```sh
for c in $CASES; do
  PYTHONPATH="$RESEARCH/build/hybrid:$PYTHONPATH" python -Bu branch_front.py "$c" zero north partial opposite baseline flat ordered fade
  python -Bu coupled.py "$c" original reed bothreed
done
```

Build the optional hybrid extension as described in the prior study. One case per worker, serial arms within each hydraulic case. The vegetation resistance bound of 0.08 is already present elsewhere in this network and within the screening range for emergent wetlands in the [USACE HEC-RAS 2D manual, table in the land cover section](https://www.hec.usace.army.mil/software/hec-ras/documentation/HEC-RAS_2D_Users_Manual_v6.5.pdf#page=32). This is a high-resistance sensitivity test. Satellite color cannot supply Manning's n. Substep changes, wetting, shifted gate settings or unmatched initial volumes must be considered before assigning a hydraulic effect to a physical change.

