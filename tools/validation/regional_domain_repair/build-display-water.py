import json,hashlib,sys
from pathlib import Path
from shapely.geometry import shape,mapping,box,Polygon,LineString
from shapely.ops import unary_union
p=Path(sys.argv[1]); repo=Path(sys.argv[2])
for r in ['rhine-meuse','columbia']:
 raw=p/f'{r}-display-water-raw.geojson'; source=p/f'{r}-display-water-source.json'
 s=json.loads(source.read_text()); fc=json.loads(raw.read_text()); b=box(*s['coverage_bbox'])
 support=[]
 for reach in s['reaches']:
  geo=json.loads((p/f'{r}-geometry-{reach}.json').read_text())
  if 'lon' in geo:
   support.extend(Polygon([(geo['lon'][i],geo['lat'][i]) for i in tri]) for tri in geo['triangles'])
  else:
   # Conservative degree envelope per line; shorelines remain unmodified.
   support.extend(LineString(line).buffer(e.get('width_m',0)/2/60000) for line,e in zip(geo['lines'],geo['elements']) if len(line)>1)
 domain=unary_union(support)
 geoms=[]
 for f in fc['features']:
  g=shape(f['geometry']);g=g if g.is_valid else g.buffer(0)
  if not g.is_empty and g.intersects(domain):geoms.append(g.intersection(domain))
 g=unary_union(geoms).intersection(b)
 polys=[g] if g.geom_type=='Polygon' else [x for x in g.geoms if x.geom_type=='Polygon']
 out={'schema':1,'scope':'display-only','reaches':s['reaches'],'coverage_bbox':s['coverage_bbox'],'geojson':{'type':'FeatureCollection','features':[{'type':'Feature','properties':{},'geometry':mapping(x)} for x in polys]},'provenance':{'source':'OpenStreetMap water polygons from the region basemap (Protomaps)','url':s['url'],'attribution':'© OpenStreetMap contributors; Protomaps','tile_zoom':s['z'],'archive_etag':s['header'].get('etag'),'raw_geojson_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'tile_receipts_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'method':'Water polygon union clipped to coverage_bbox and represented mesh/network envelope; holes retained. Network envelope uses a conservative maximum-width buffer only to omit irrelevant water; source shorelines are not buffered or shifted. Basemap generalization at zoom 12; display support only, not hydraulic geometry.','captured_utc':'2026-12-06'}}
 if r=='columbia':out['unmodelled_connections']=[{'reach':'tidal','lon':-122.92713,'lat':46.09271,'name':'Cowlitz','detail':'Measured Cowlitz flow enters here; the upstream river channel is not represented.'}]
 def rounded(v):
  if isinstance(v,float):return round(v,6)
  if isinstance(v,(tuple,list)):return [rounded(x) for x in v]
  if isinstance(v,dict):return {k:rounded(x) for k,x in v.items()}
  return v
 out['geojson']=rounded(out['geojson'])
 out['provenance']['coordinate_encoding']='lon/lat rounded to 6 decimals (at most 0.056 m latitude); all polygon vertices and holes retained'
 target=repo/'regions'/r/'display_water.json'; target.write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
 print(r,len(polys),target.stat().st_size)
