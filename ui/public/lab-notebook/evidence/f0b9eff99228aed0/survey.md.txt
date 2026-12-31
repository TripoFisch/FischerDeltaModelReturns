# What the survey can support

## Drawings and dates

[California Department of Fish and Wildlife permit 2081‑2019‑022‑03, pages 2 and 5–7](https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=223968#page=5) refers to the May 14, 2024 bid set submitted June 4. Its design specifies bottom widths of 510 and 394 feet for the two river openings and about 220 feet for the interior opening. Interior channels use a 2 horizontal to 1 vertical side slope. The northern entry includes a gradual velocity transition designed to reduce eddies where predators could gather. [Figure 2 on page 42](https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=223968#page=42) retains an earlier concept overlay on 2016 aerial photography, so its polygons cannot establish final dimensions.

The [September 2026 state notice](https://ceqanet.lci.ca.gov/2013052056/10) and [third addendum, pages 12–14](https://ceqanet.lci.ca.gov/2013052056/10/Attachment/R0vXEI#page=12) describe retaining 220 acres of woody vegetation outside excavation areas and no planned change to the breach locations. The [state restoration inventory](https://cwc.ca.gov/Home/Programs/Integrated-Science-and-Engineering/Restoration-Mitigation-Compliance/Delta-Projects) reports project completion in October 2026. Project completion does not establish the moment the river first reached a particular basin. No as-built survey, measured spur depth in 2026 or exact opening clock was available.

## Which side of the levee matters

The [early 2014 plan, §6.2.12](https://cawaterlibrary.net/wp-content/uploads/2019/07/Conceptual-Restoration-Plan-2014.pdf) described the spur bed as 5–8 ft below NAVD88 and explored dredging to 16 feet below. The [2019 environmental assessment, §§2.2.15 and 2.3](https://www.usbr.gov/mp/nepa/includes/documentShow.php?Doc_ID=55070#page=31) places the southern opening at the end of a spur, and describes avoiding dredging. That old depth range is appropriate as a physical bound for a trial. An image of apparent surface width cannot establish the submerged shape.

The [NAIP 2016 natural-color aerial imagery distributed by CDFW](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2016/ImageServer) was retrieved at 5 m and 1 m in NAD83 / UTM zone 10N. The original California catalog service returned no JPEG and the national server timed out. The working state service is selected by the wildlife argument to aerial.py. The figures in locations.json and external.json retain the unsuccessful pixel checks. Colored overlays, nearly featureless surfaces and repetitive straight shorelines can obscure a clear match. Do not infer subpixel accuracy from the method's plausible fitted scale. The manually identified features are conditioned on the design and are not independent validation of that transformation.

The coarse projected site remains on the same reach even with wide uncertainty in the **northern** connection. The **southern** project end alone is ambiguous because it lies more than 300 m from the nearest main channel. The separate route of open water is visible in the high-resolution aerial frame. Trace that spur to its confluence. The spur mouth gives an unambiguous reach assignment under the stated distance screen. These coarse bounds support a sensitivity on channel 390. They do not warrant moving live nodes or certifying modern channel dimensions.

## Reproduction

Use Python with NumPy, SciPy, Shapely, pyproj, pypdf and Pillow. Add this directory and the previous fork_downstream and fork project paths to PYTHONPATH. Use a new secure FOLDER. Run get_plates.py FOLDER permit, aerial.py FOLDER wildlife and fine.py FOLDER. For the exact inputs check digests in mouth.json. The files remain local.

Run fit_plates.py FOLDER FOLDER/locations.json, external.py FOLDER FOLDER/external.json and trace_spur.py EXTRACT_ZIP FOLDER FOLDER/mouth.json. EXTRACT_ZIP is the original channel map bundle used in the downstream study. The first two commands record the failed checks intact. verify.py checks published summaries without the images.
