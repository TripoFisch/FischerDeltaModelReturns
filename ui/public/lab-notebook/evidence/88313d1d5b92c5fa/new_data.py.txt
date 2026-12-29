"""Retrieve the six fixed history windows before permitting any target queries."""
from pathlib import Path
import json
import sys
import download


def select():
    picked = json.loads(Path("screen.json").read_text())["schedule"]
    assert picked==dict(SFB1203="2012-05-20",SFB1204="2012-05-21",
                        PUG1502="2015-05-30",PUG1503="2015-05-29",
                        LIS1001="2010-04-29",LIS1013="2010-04-28")
    download.SCHEDULE.clear()
    download.SCHEDULE.update(picked)


if __name__=="__main__":
    select()
    download.main(sys.argv[1])
