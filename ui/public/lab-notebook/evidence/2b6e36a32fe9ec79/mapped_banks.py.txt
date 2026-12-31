"""Independent boundary and two opening locations from historic maps, with no stage readings."""
from urllib.parse import urlencode

from locations import utm
from connections import xy


NORTHTILE = "a22c7a2f9e404c2ccc6603d3c79aedd8fdc78b7d48b5891e4c909f5e061afe2c"
SOURCE = "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2016/ImageServer/"
FRAME = (616000,4243000,619000,4247000)
NORTH_URL = SOURCE+"exportImage?"+urlencode(dict(bbox=",".join(map(str,FRAME)),bboxSR=26910,
                                                  imageSR=26910,size="600,800",format="jpg",f="image"))

# Continue the same 5 m CDFW 2016 frame. The supplement has its top left
# corner at pixel (600,-400) in the Liberty photo. Use interior bank edges.
TRACE = ((707,226),(849,226),(866,226),(870,208),(870,-98),(1075,-98),
         (1066,-58),(1043,2),(1025,55),(1008,101),(984,174),(969,233),
         (955,305),(939,383),(924,462),(904,552),(884,702),(865,831),
         (840,980),(823,1094),(806,1210),(790,1224),(744,1237),(727,1170),
         (722,1011),(720,825),(716,632),(712,530),(709,349))

# Static USGS station catalogue coordinates in longitude, latitude. The local
# opening window is not a station time series and does not set hydraulic stage.
NORTH = (-121.658186111111,38.3354111111111)
SOUTH = (-121.662225,38.2903861111111)
LHT_N = utm(*NORTH)
LHT_S = utm(*SOUTH)
BANK = xy(TRACE)
# The centerline of the cut extending east beyond the 399 terminus,
# and the adjacent southern tract connection on the other side of the levee.
ARM_N = xy(((694,215),(708,216),(770,218),(826,219),(853,223)))
ARM_S = xy(((754,1271),(782,1256),(796,1236),(798,1224)))
