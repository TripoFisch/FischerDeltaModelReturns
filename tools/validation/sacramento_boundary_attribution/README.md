# Sacramento boundary attribution: distinguish external gaps from internal errors

This bounded follow-up establishes a stronger constraint on the unresolved budget: **an error in internal Verona discharge cannot close both adjacent reaches** under any of the 20 retained window/storage cases. In November transfer, reducing Verona by the 57.568 m3/s needed to erase the upper deficit would move the lower residual from +11.328 to -46.240 m3/s. The exterior deficit remains -46.240 m3/s. These are diagnostic requirements, never applied corrections. The actual upper result remains **-57.568 m3/s**, or **50.982 million m3**, with the old median geometry.

The [protocol](plan.json) was [frozen](freeze.json) at **2026-12-06 04:35:43 UTC**, SHA256 `4db527ffeba9e858740732c2dee712bf7e98484c4b0e29658918e325315bcb82`. All five April/November controls were already exposed. This is retrospective structural attribution, not independent forecast validation. No old experiment, geometry, mask, source or production file changed.

## New source evidence

The [source audit](source-audit.json) distinguishes provider availability, successful retrieval and scientific eligibility:

| Source | New finding | Eligible new flow? |
|---|---|---|
| [WDL A02939Q](https://wdl.water.ca.gov/WaterDataLibrary/StationDetails.aspx?Station=A02939Q&source=map), CDEC RCS | Primary raw flow and velocity products are listed through December 2, 2026. Official quality-code definitions were retrieved. Two exact station-form replays returned empty output pages. | No exported observations, units, record-level QC, raw sign convention or clock verified. This does **not** mean the data do not exist. |
| [Sites/RD108 board attachment](https://sitesproject.org/wp-content/uploads/2025/12/02-09-Operations-Agreement-with-Reclamation-District-108-11.20.26.pdf) | Visually watermarked **DRAFT**. Table B.1 describes separate KLOG slides/flaps/screens and an ungated Ridge Cut connection about 1,800 ft upstream. | Corroborating topology; neither an executed agreement nor contemporary operations. |
| [DWR 2023-2025 operations plan](https://www.deltacouncil.ca.gov/pdf/science-program/review-documents/2024-02-28-appendix-d-north-delta-food-subsidies-operations-and-monitoring-plan.pdf) | Documents Sacramento-to-Colusa pumping/reuse and planned contractor NAVD88 stage/flow monitoring. | Targets and monitoring plans are not 2026 hydrographs or a KLG/KNL datum tie. |
| [NIC](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=NIC), [BPG](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=BPG), [BRW](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=BRW) | NIC supplies stage; BPG flow ended in August 2025 with an unmaintained rating. BRW is the Wheatland USGS/DWR mirror. | No independent lower Feather/Bear mouth discharge. Stage floors and differing vertical references remain explicit. |
| [Garden Highway winter-diversion study](https://www.waterboards.ca.gov/waterrights/water_issues/programs/ceqa/docs/2024/a031191-pis.pdf) | Documents an existing Feather intake downstream of the FSB compliance control and intervening diversion rights. | Proposed rates/seasonal volumes are not observed withdrawals. |

Fifteen primary requests produced fourteen HTTP-success replies and one bathymetry-metadata timeout. HTTP success did not make the empty form responses scientifically usable. The public [source archive](source-evidence.tar.gz) retains original replies, request bodies, declarations and failures. The browser fallback was unavailable. A hand-entered time typo in the supplemental WDL protocol is preserved with a [sequencing note](wdl-protocol-time-note.json); the actual pre-request file timestamp and hashed retrieval receipt govern, not that literal field. The first Linux launcher failed on CRLF before creating its research directory; its bytes are also retained. The [exact executed acquisition source](executed-acquisition-source.tar.gz) matches every request declaration. A later [lint-only cleanup](acquisition-source-cleanup.json) removes an unused import from the current `fetch_wdl.py`; the executed original remains intact.

## Explicit control-volume cut

```mermaid
flowchart LR
  W[Wilkins] --> S[Sacramento upper]
  F[FSB, includes Yuba] --> FL[Lower Feather]
  B[Wheatland Bear gauge] --> BL[Lower Bear]
  BL --> FL
  FL --> S
  C[Colusa Drain gauge] --> CL[Lower Colusa]
  CL -->|Ridge Cut exterior exchange| Y[Yolo side]
  CL -->|KLOG internal outlet| S
  BS[Butte Slough gauge] --> SU[Lower Sutter]
  SU -->|Internal outlets| S
  S -->|Big Notch exterior outflow| Y
  S -->|Verona shared gauge| L[Sacramento lower]
  A[American gauge] --> L
  L --> FP[Freeport]
```

The upper cut includes lower Feather, lower Bear, lower Colusa and lower Sutter. Its measured terms remain Wilkins + FSB + Bear + CDR - RCS - FWB + BSL - Verona. Unmeasured laterals, withdrawals, Tisdale and storage remain unresolved. The graph is a simultaneous conservation statement, not an instantaneous routing model.

KLOG and Sutter outlets are internal to this expanded volume. A direct-outlet alternative must remove the corresponding upstream compartment and change its storage/lateral terms. Adding both cuts duplicates water. A transfer from the included Sacramento reach into included Colusa cancels; its return cannot be added alone. Yuba is already inside FSB, and BRW is not extra water beside USGS Bear. Unknown exterior withdrawals deepen a negative inflow-minus-outflow-minus-storage residual; additional exterior inflow or storage release can reduce it.

The separate publication repair identified by the root agent restores omitted downstream Bear flow in the production Feather handoff. This diagnostic already counted Bear. That implementation repair is **not** a reduction of the measured Sacramento budget gap.

## Reproduce without modifying receipts

From repository root, using standard-library Python:

```sh
python tools/validation/sacramento_boundary_attribution/audit.py tools/validation/sacramento_boundary_attribution
python python/tests/test_sacramento_boundary_attribution.py
```

The audit reads the retained result and archived immutable controls, imports no producer code and writes no files. It passes **2,589 scalar checks**. Ten focused conservation tests pass locally and on compute. The [results](RESULTS.md) retain all five masks, four old storage cases, eight single-source requirements and 18 lower-reach harms.

To reproduce the numerical analysis offline on Linux, from this directory:

```sh
mkdir /tmp/sacramento-boundary-replay
tar -xzf analysis-source.tar.gz -C /tmp/sacramento-boundary-replay
python /tmp/sacramento-boundary-replay/source/run.py /tmp/sacramento-boundary-replay
python /tmp/sacramento-boundary-replay/tests/test_sacramento_boundary_attribution.py
```

The producer refuses an existing `run1`. No network or external cache is needed for this replay. [Executed source and controls](analysis-source.tar.gz), [source catalogue](evidence/source-catalogue.json), [compute receipt](evidence/execution.json), [journal](evidence/execution.log) and [public manifest](evidence/manifest.json) record provenance. Compute root is `/srv/fdmr-compute/research/sacramento-boundary-20261206z`; every unit used one CPU, 5 GiB, zero swap, one numerical thread and `fdmr-research-hour.slice` with the required environment file.

## Decision

Retain the explicit graph and source identities. Next obtain the primary RCS raw export with its clock/QC, or a dated KLG/KNL reference tie plus hardware mapping and independently checked discharge; a current connected stage-volume survey would address a different missing term. No current gate rating, missing flow, withdrawal history, datum adjustment or storage volume was invented. No production correction or independent-event improvement is claimed.
