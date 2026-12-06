import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('retained_intake', HERE/'inspect_retained.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def test_source_member_cannot_escape_or_descend(tmp_path):
    inside = tmp_path/'root'
    inside.mkdir()
    (tmp_path/'outside.nc').write_bytes(b'outside')
    (inside/'nested').mkdir()
    (inside/'nested/file.nc').write_bytes(b'not a direct receipt child')
    for name in ('../outside.nc','nested/file.nc'):
        with pytest.raises(ValueError, match='regular direct child'):
            m.safe_member(inside,name)


def test_native_hash_mismatch_stops_before_decoding(tmp_path):
    (tmp_path/'field.nc').write_bytes(b'not netCDF')
    receipts=tmp_path/'receipt.json'
    receipts.write_text(json.dumps({'fields':[{'available':True,'file':'field.nc','sha256':'0'*64,'bytes':10}]}))
    with pytest.raises(ValueError, match='receipt mismatch'):
        m.inspect_native(receipts,tmp_path)


def test_modern_archive_headers_and_clock_without_loading_field_arrays(tmp_path):
    folder=tmp_path/'results/fields-h2'
    folder.mkdir(parents=True)
    path=folder/'series.npz'
    np.savez_compressed(path,t=np.array([1,2,3],dtype=np.int64),velocity=np.ones((3,10)))
    before=path.read_bytes()
    result=m.inspect_modern(tmp_path)
    series=result['files'][0]
    assert series['clock']=={'member':'t','count':3,'first':1.,'last':3.}
    assert series['members']['velocity.npy']['shape']==[3,10]
    assert not result['files'][1]['available'] and not result['files'][2]['available']
    assert path.read_bytes()==before
