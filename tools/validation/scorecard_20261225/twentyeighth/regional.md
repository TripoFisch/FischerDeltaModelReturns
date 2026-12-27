# Wider Delta choice before scoring

First Mallard improved on the primary and repeated starts with the
six extra reaches but the raw count lost one extremely close comparison
at Martinez. Keep the original Delta-wide safeguard.

Initialize the western confluence from Antioch and Emmaton. Keep the
Antioch increment out of upstream branches 83 and 46–49. On December
5/7/9 extending it up those branches more than doubled error at
Prisoners Point. Let the salt move by transport once the forecast begins.
Do not propagate the Rio Vista correction upstream to Liberty Island.
Use a separate tidal day at Liberty. In the central Delta and at the
Cross Channel use shorter 3 km distance scales. Use the same innovation,
staleness, overlap, positivity and charge limits as before.

```json
[
 {"site":"ANH","source":"cdec","channel":51,"length_m":10000,"channels":[50,51,52,53,285,286,287,288,437,443,438]},
 {"site":"EMM","source":"cdec","channel":495,"length_m":10000,"channels":[432,433,434,435,436,494,495]},
 {"site":"DSJ","source":"cdec","channel":274,"length_m":3000,"channels":[263,264,265,266,267,268,269,270,271,272,273,274,275]},
 {"site":"FAL","source":"cdec","channel":279,"length_m":3000,"channels":[276,277,278,279,280]},
 {"site":"PPT","source":"cdec","channel":42,"length_m":3000,"channels":[33,34,35,36,37,38,39,40,41,42,43,44,45]},
 {"site":"DLC","source":"cdec","channel":365,"length_m":3000,"channels":[365]},
 {"site":"LIB","source":"cdec","channel":404,"length_m":10000,"channels":[399,400,401,402,403,404,405]}
]
```

On Dec 5/7/9 and 6/8/10 respectively these additional starts lowered
error at Antioch by 12.6% and 14.9%, False River by 27.8% and 11.7%,
Dutch Slough by 16.6% and 4.5%, Liberty Island by 9.1% and 8.3%, and
the Cross Channel by 55.1% and 52.1%. No station lost over 5% in a lead
band on those subsets. Adding Holland made the Bacon Island forecast
worse. Leave Holland out. Do not use Middle River or either NDBC
salinity feed.

Score the seven starts separately and with the marsh physics. If the
whole region fails, isolate the two western arms, the three central
starts and the two northern starts, in that order, and retain only
geographically complete groups that meet the same tests. Do not remove
a failed score from the evaluation. Require joint validation for any
combination. Apply [the protocol](protocol.md) to every candidate.
The primary regional target is the median ratio across the added gauges.
