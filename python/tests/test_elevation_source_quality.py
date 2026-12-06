"""Provider flags cannot become a permissive suspect view in the passive report."""
import importlib.util
from pathlib import Path


def test_flagged_noaa_level_is_unknown_not_accepted_suspect():
    path = Path(__file__).resolve().parents[2] / 'tools/validation/elevation_checks/run.py'
    spec = importlib.util.spec_from_file_location('elevation_source_report', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    data = {'data': [
        {'t': '2026-11-21 00:00', 'v': '1', 'q': 'v', 'f': '0,0,0,0'},
        {'t': '2026-11-21 00:06', 'v': '2', 'q': 'p', 'f': '0,0,0,0'},
        {'t': '2026-11-21 00:12', 'v': '3', 'q': 'v', 'f': '1,0,0,0'},
    ]}
    records, counts = module.stations({'noaa-test': (data, 'test-hash')}, 0, 2**62)
    assert [v.quality for v in records['test'].values()] == ['good', 'suspect', 'unknown']
    assert counts['test']['quality'] == {'good': 1, 'suspect': 1, 'unknown': 1}
