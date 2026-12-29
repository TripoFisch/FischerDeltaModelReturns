"""Static 2022 NAIP pixel references frozen before requesting the site-wide terrain."""
ENVELOPE=[
    (342,156),(536,158),(546,196),(589,211),(604,265),(608,305),
    (603,454),(604,566),(604,639),(578,646),(536,669),(497,682),
    (474,676),(453,628),(434,590),(422,575),(385,565),(369,557),
    (316,526),(247,507),(223,493),(219,476),(237,441),(267,416),
    (306,386),(338,351),(352,328),(357,288),(354,244),(344,188)]
TESTS={
    "inlet":(375,364),"west":(264,462),"north":(403,232),
    "inner":(498,330),"south":(480,620),"east_salt":(566,586),
    "road_inside":(580,299),"road_outside":(654,286),
    "external_south":(548,726),"slough":(327,312),
}
# Test connectivity beneath or across the road without going around the inlet.
ROAD=(554,260,680,326)
