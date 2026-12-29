"""Compare independently supplied Emmaton station and channel coordinates."""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import re


HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("salinity_geometry_run",HERE/"run.py")
run=importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[]

    def handle_data(self,data):
        self.parts.append(data)


def main():
    import shapefile
    from pyproj import CRS,Transformer
    from shapely.geometry import LineString,Point
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("grid","metadata","hydro-row","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    hydro=json.loads(args.hydro_row.read_text())
    row=hydro["row"]
    def shapes(suffix):
        file=next(args.grid.glob("*Hist_"+suffix+".shp"))
        return file,{record.record.as_dict()["id"]:record.shape for record in shapefile.Reader(str(file)).iterShapeRecords()}
    channel_path,channels=shapes("channels_centerlines")
    _,nodes=shapes("nodes")
    _,stations=shapes("stations")
    shape=channels[row["chan_no"]]
    if len(shape.parts)!=1:
        raise ValueError("channel has multiple disconnected geometry parts")
    points=list(shape.points)
    up,down=Point(nodes[row["upnode"]].points[0]),Point(nodes[row["downnode"]].points[0])
    reversed_line=up.distance(Point(points[-1]))<up.distance(Point(points[0]))
    if reversed_line:
        points.reverse()
    line=LineString(points)
    text=Text();text.feed(args.metadata.read_text(encoding="utf-8"));text=" ".join(text.parts)
    lat=float(re.search(r"Latitude\s+([-\d.]+)",text).group(1))
    lon=float(re.search(r"Longitude\s+([-\d.]+)",text).group(1))
    crs=CRS.from_wkt(channel_path.with_suffix(".prj").read_text())
    transform=Transformer.from_crs("EPSG:4326",crs,always_xy=True)
    current=Point(transform.transform(lon,lat))
    old=Point(stations["emm"].points[0]);old_bottom=Point(stations["emm2"].points[0])
    fraction=4177/row["length"]
    modeled=line.interpolate(fraction*line.length)
    result={"schema":1,"channel":row,"source_hydro":hydro,
        "current_cdec":{"latitude":lat,"longitude":lon,"assumed_coordinate_crs":"EPSG:4326; CDEC metadata does not state horizontal datum"},
        "dwr_crs_wkt":crs.to_wkt(),"line_reversed_to_upnode":reversed_line,
        "modeled_distance_from_upstream_ft":4177,"modeled_fraction":fraction,
        "modeled_channel_length_m":row["length"]*.3048,"drawn_centerline_length_m":line.length,
        "upnode_to_drawn_upstream_end_m":up.distance(Point(points[0])),
        "downnode_to_drawn_downstream_end_m":down.distance(Point(points[-1])),
        "cdec_to_dwr_emm_station_m":current.distance(old),"cdec_to_dwr_emm2_station_m":current.distance(old_bottom),
        "dwr_emm_emm2_collocated":old.equals(old_bottom),
        "cdec_to_modeled_centerline_location_m":current.distance(modeled),
        "cdec_to_nearest_channel_centerline_m":line.distance(current),
        "nearest_centerline_distance_from_upstream_m":line.project(current),
        "dwr_emm_to_modeled_centerline_location_m":old.distance(modeled),
        "sha256":{str(p):run.sha(p) for p in [Path(__file__),args.metadata,args.hydro_row,*sorted(args.grid.glob('*'))] if p.is_file()},
        "interpretation":"DWR EMM and EMM2 are collocated and agree closely with the current station registry. Both implementations use the same documented channel-end output. The bank/station point is offset from the drawn centreline and node positions are schematic; this does not establish a gross wrong-station error or justify moving the output by a fitted distance. Sensor depth, cross-sectional representation and horizontal-datum precision remain uncertain."}
    run.save(args.out,result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('sha256','dwr_crs_wkt','source_hydro')},indent=2))


if __name__=="__main__":
    main()
