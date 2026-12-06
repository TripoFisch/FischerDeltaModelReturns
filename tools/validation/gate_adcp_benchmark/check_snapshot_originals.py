"""Read original ASCII tokens/native netCDF independently of producer modules."""
import csv
import gzip
import hashlib
import itertools
import json
import sys
import zipfile
from pathlib import Path

from scipy.io import netcdf_file


def run(root):
    out=root/'evidence';receipt=json.loads((out/'snapshot-source.json').read_text())
    source=root/'originals'/receipt['file'];h=hashlib.sha256()
    with source.open('rb') as f:
        while block:=f.read(1024*1024):h.update(block)
    assert h.hexdigest()==receipt['sha256'] and source.stat().st_size==receipt['bytes']
    with gzip.open(out/'snapshot-profiles.json.gz','rt') as f:profiles=json.load(f)
    with (out/'snapshot-pairs.csv').open() as f:rows=list(csv.DictReader(f))
    checks=0
    def close(a,b):
        nonlocal checks
        checks+=1;assert abs(float(a)-float(b))<1e-10,(a,b)
    with netcdf_file(source,mmap=False) as f:
        for p in profiles:
            face=p['face_zero_based'];nodes=p['nodes_zero_based']
            assert (f.variables['nv'].data[:,face]-1).tolist()==nodes
            for j,node in enumerate(nodes):
                close((float(f.variables['lon'].data[node])+180)%360-180,p['triangle_lon_lat'][j][0])
                close(f.variables['lat'].data[node],p['triangle_lon_lat'][j][1])
                close(f.variables['h'].data[node],p['h_nodes_m'][j]);close(f.variables['zeta'].data[0,node],p['zeta_nodes_m'][j])
                for layer in range(21):close(f.variables['siglev'].data[layer,node],p['siglev_nodes'][layer][j])
            for k in ('u','v'):
                for layer in range(20):close(f.variables[k].data[0,layer,face],p['native_layer_'+k][layer])
    observed={};positions={}
    member=json.loads((out/'snapshot-results.json').read_text())['observation_member']
    with zipfile.ZipFile(root/'originals'/'2017_February.zip') as z,z.open(member) as f:
        list(itertools.islice(f,3))
        for leader in f:
            if not leader.strip():continue
            values=leader.split();sequence=int(values[7]);assert int(values[8])==5
            headers=list(itertools.islice(f,5));n=int(headers[4].split()[0]);nav=list(map(float,headers[2].split()))
            positions[sequence]=nav[:2]
            for raw in itertools.islice(f,n):
                b=list(map(float,raw.split()));observed[sequence,b[0]]=b
    for p in profiles:
        lat,lon=positions[p['ensemble']];close(lon,p['point_lon_lat'][0]);close(lat,p['point_lon_lat'][1])
    for row in rows:
        b=observed[int(row['ensemble']),float(row['depth_m'])]
        assert b[3]!=-32768 and b[4]!=-32768
        close(b[3]/100,row['obs_u']);close(b[4]/100,row['obs_v']);close(b[11],row['percent_good'])
    result={'passed':True,'scalar_checks':checks,'pairs':len(rows),'profiles':len(profiles),
            'scope':'Direct original native connectivity, node geometry, water level, sigma interfaces, layer vectors, original navigation, observed components and percent-good; no producer module imports.'}
    (out/'snapshot-originals-check.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':run(Path(sys.argv[1]))
