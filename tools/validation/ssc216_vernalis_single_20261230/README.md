# Count eligible single-vertical collections by sampling date

Run with the [original transfer setup](../ssc216_vernalis_transfer_20261230/README.md). In this follow-up every activity and result key attached to a target sample must be unique in the full public station selection. The original stop is reproduced independently. After confirming that both affected records belong to a different collection method, the method filter removes all 68 non-target records before the original numerical checks. All received values and original identifiers remain untouched.

~~~sh
M=tools/validation/ssc216_vernalis_single_20261230
python -B -m pytest -p no:cacheprovider -q "$M/check_keys.py"
python -B "$M/protect_keys.py" "$WEB" "$OUT/check.json"
cmp "$OUT/check.json" "$M/check.json"
~~~

In check.json, “all” and “later” describe the full date range and the period after the Freeport scale factors were set. The missing triplets leave every score empty. A false pass flag with zero support represents no test. No concentration comparison with another river was attempted.

There were 323 eligible single-vertical samples, all using the US D-74-AL apparatus. No local date contained exactly three such samples. We retained the five-minute and sample-count constraints. A larger archive or planned repeat collections are needed. This study does not address the separate question of how upstream loads travel from Vernalis to Mossdale.
