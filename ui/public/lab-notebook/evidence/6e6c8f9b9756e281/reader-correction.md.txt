# Archive reader correction

The first frozen inventory command failed before returning any USGS velocity matrix or field timing results. In usgs.py the loop index of a Python comprehension was not visible in the count assertion immediately afterward. The traceback ended at line 47 of the formatted script with a NameError for i. The first attempt produced no archive.json.

The corrected usgs_read.py counts the lines explicitly while retaining only the same preregistered monthly windows. intake.py now imports that reader and names the frozen check support to preserve archive.sha256 unchanged. Nothing changes in the observations, exclusion rules, geometry, threshold or method. Both attempts are retained.
