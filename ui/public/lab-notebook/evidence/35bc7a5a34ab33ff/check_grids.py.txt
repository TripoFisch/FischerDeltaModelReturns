import capture as c
from pathlib import Path
import tempfile,json
reaches=[]
with tempfile.TemporaryDirectory() as tmp:
 folder=Path(tmp)
 (folder/'geometry').mkdir()
 for name in ['bay','coast']:
  reach=next(Path('../mesh-history',name).rglob('reach.json')).resolve()
  reaches.append(json.loads(reach.read_bytes()))
  (folder/name).symlink_to(reach.parent/name)
  (folder/'geometry'/(name+'.json')).symlink_to(reach.parent/'geometry'/(name+'.json'))
 with c.readonly(Path('../mesh-history/store/fdmr.sqlite')) as db:
  def extract(items):
   return c.extract(folder,Path('regions/sf-bay-delta'),dict(reaches=items,time=items[0]['time']),1798683881,db)
  original=extract(reaches[:1]);joined=extract(reaches)
  for old,new in zip(original['sites'],joined['sites'],strict=True):
   if old['id']=='9415020':
    assert new['reach']=='coast' and old['element'] is None and new['element']==759 and len(new['levels_m'])==336
   else:assert old==new
  print('unchanged Bay sites and one new coastal series verified')
