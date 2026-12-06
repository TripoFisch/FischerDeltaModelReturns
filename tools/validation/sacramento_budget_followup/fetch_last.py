"""Two exact links discovered on retained official source pages."""
import sys
import fetch
fetch.acquire(sys.argv[1],{
    'wdl_RCS_quality':'https://wdl.water.ca.gov/WaterDataLibrary/StationDetails.aspx?Station=A02939Q&source=map',
    'cdec_station_information':'https://cdec.water.ca.gov/staInfo.html',
})
