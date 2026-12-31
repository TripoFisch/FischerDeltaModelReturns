"""Fixed interior and control polygons in the 2016 public orthoimage pixel coordinates."""
from datetime import datetime, timezone

# NAD83 / UTM zone 10. Pixel vertices use corner coordinates.
X,Y,S = 614500.,4239800.,5.
BOUNDARIES = {
    "north":((620,290),(766,254),(795,323),(810,418),(865,460),(823,538),(810,655),
             (774,708),(682,772),(619,870),(595,985),(472,986),(529,732),(570,523)),
    "south":((452,1032),(578,1032),(548,1107),(528,1208),(450,1265),(430,1361),(377,1377)),
    "river":((537,393),(556,393),(453,844),(431,844)),
    "field":((918,742),(1040,742),(1040,870),(918,870)),
}

# Each box can include water on both sides. Test whether an uninterrupted line
# connects the specified edges or endpoint windows within that box.
# (left, top, right, bottom), start window, end window.
LINKS = {
    "northern":((572,924,683,1006),(609,972,634,996),(572,945,585,1002)),
    "internal":((443,982,605,1050),(449,984,603,993),(449,1037,603,1049)),
    "southern":((449,1136,543,1237),(492,1170,522,1210),(456,1142,488,1166)),
    "spur":((438,1158,547,1309),(456,1279,481,1299),(487,1173,506,1196)),
}

# Strict clock boundaries in UTC, from the previously opened archive.
STARTS = ("08-19","09-03","10-03","10-18","11-02","11-19")


def interval(day):
    if day not in STARTS:
        raise ValueError(day)
    a = datetime.fromisoformat("2026-"+day+"T08:00:00+00:00")
    b = datetime.fromtimestamp(a.timestamp()+14*86400,timezone.utc)
    return (a.replace(hour=12) if day=="11-19" else a),b
