"""Recompute derived curve scores from unchanged native arrival arrays."""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('full_field_curve_rescoring', HERE / 'field_curves.py')
field = importlib.util.module_from_spec(spec)
spec.loader.exec_module(field)


def rescore(result_path, curves_path, output):
    result_path, curves_path, output = map(Path, (result_path, curves_path, output))
    if output.exists():
        raise FileExistsError('Preserve original derived scores; use a new output file')
    result = json.loads(result_path.read_text(encoding='utf-8'))
    if field.sha(curves_path) != result['curves_sha256']:
        raise ValueError('Arrival archive differs from executed native result')
    with np.load(curves_path, allow_pickle=False) as arrays:
        for row in result['results']:
            key = f"case{row['case']}_{row['variant']}_{row['run']}_site{row['site']}"
            metrics, histogram = field.full_mass_summary(arrays[key + '_arrivals_h'],
                arrays[key + '_observation_times_h'], arrays[key + '_observation_conservative_ppb'])
            # A moment-scoring correction must not quietly change the curves.
            for values, suffix in zip(histogram, ('_bin_edges_h', '_pred_density_per_h', '_obs_density_per_h'), strict=True):
                np.testing.assert_array_equal(values, arrays[key + suffix])
            row['metrics'].update(metrics)
    result['derived_score_correction'] = {
        'original_result_sha256': field.sha(result_path), 'native_arrays_unchanged': True,
        'scoring_code_sha256': field.sha(HERE / 'field_curves.py'),
        'rescore_code_sha256': field.sha(__file__),
        'reason': 'Independent review: exact piecewise-linear first/second concentration moments replace knotwise product trapezoids. Full-distribution L1 and arrival peak remain null when censored/unarrived; arrived-subdistribution distance is separately named. Original native code hash and all input/arrival hashes retained. No executed row is censored.'}
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8', newline='\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('results', 'curves', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    rescore(args.results, args.curves, args.output)
