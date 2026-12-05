"""Attach physical geometry and exact source traces to the hour268 local bound."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path

import numpy as np

from tools.validation.coastal_flux_e4.method import product_moments
from tools.validation.coastal_flux_e4.probe import Inputs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("bound", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    i = Inputs(a.input)
    m = i.model
    bound = json.loads(a.bound.read_text())
    cell, hour = bound['triangle'], bound['hour']
    nodes = m.tri[cell]
    xy = m.xy[nodes]
    lengths = np.linalg.norm(np.roll(xy, -1, axis=0)-xy, axis=1)
    area = float(m.area[cell])
    h, u, bh, bu = i.fields(hour)
    records = []
    for edge in m.fixed:
        if m.owners[edge][0] != cell:
            continue
        ends = m.edges[edge]
        aa, bb = ends
        n = np.array([m.xy[bb, 1]-m.xy[aa, 1], m.xy[aa, 0]-m.xy[bb, 0]])*m.signs[edge][0]
        normal = n/np.linalg.norm(n)
        record = {'edge_id': int(edge), 'coast_nodes': ends.tolist(), 'kind': 'join' if edge in m.join else 'land',
            'length_m': float(np.linalg.norm(n)), 'xy_m': m.xy[ends].tolist(), 'coast_H_m': h[ends].tolist(),
            'coast_level_m': (h-i.bed)[ends].tolist(), 'coast_velocity_m_s': u[ends].tolist(),
            'coast_outward_normal_velocity_m_s': (u[ends]@normal).tolist()}
        if edge in m.join:
            k = int(np.flatnonzero(m.join == edge)[0])
            bay = i.bay_trace_edges[k]
            s = np.array([0., .25, .5, .75, 1.])
            bay_h = bh[bay[0]]*(1-s)+bh[bay[1]]*s
            bay_u = bu[bay[0]]*(1-s[:, None])+bu[bay[1]]*s[:, None]
            record.update(bay_nodes=bay.tolist(), bay_H_m=bh[bay].tolist(),
                bay_level_m=(bh-i.bay_bed)[bay].tolist(), bay_velocity_m_s=bu[bay].tolist(),
                bay_velocity_along_coast_outward_normal_m_s=(bu[bay]@normal).tolist(),
                normalized_edge_s=s.tolist(), bay_transport_along_coast_outward_normal_m2_s=(bay_h*(bay_u@normal)).tolist(),
                bay_outward_zeroth_first_moments_m3_s=[float(x[0]) for x in product_moments(i.bay_xy, bay[None], -n[None], bh, bu)],
                coast_outward_zeroth_first_moments_m3_s=[float(x[0]) for x in product_moments(m.xy, ends[None], n[None], h, u)])
        records.append(record)
    lonlat = np.c_[i.values['coast_lon'][nodes], i.values['coast_lat'][nodes]]
    answer = {'hour_index': hour, 'utc': datetime.datetime.fromtimestamp(float(i.times[hour]), datetime.UTC).isoformat(),
        'triangle': cell, 'coast_nodes': nodes.tolist(), 'lon_lat_approximate_vertices': lonlat.tolist(),
        'lon_lat_approximate_centroid': lonlat.mean(axis=0).tolist(),
        'location_note': 'Geographic coordinates are source-series positions for the exact serialized node IDs; metric geometry is the published rounded xy (<=0.05m coordinate rounding).',
        'xy_m': xy.tolist(), 'edge_lengths_m': lengths.tolist(), 'area_m2': area,
        'longest_edge_over_shortest_altitude': float(lengths.max()**2/(2*area)),
        'equilateral_quality_4sqrt3_area_over_sum_edge_squared': float(4*np.sqrt(3)*area/np.sum(lengths**2)),
        'H_m': h[nodes].tolist(), 'bed_m': i.bed[nodes].tolist(), 'fixed_edges': records,
        'local_minimum_gradient_over_control': bound['lower_bound_over_control'],
        'original_bound_ratio': 2., 'guarded_bound_ratio': 2*(1-1e-6),
        'fails_original_bound': bound['lower_bound_over_control'] > 2,
        'fails_guarded_bound': bound['lower_bound_over_control'] > 2*(1-1e-6),
        'bound_sha256': hashlib.sha256(a.bound.read_bytes()).hexdigest(),
        'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    a.output.write_text(json.dumps(answer, indent=2)+'\n')
    print(json.dumps(answer))


if __name__ == '__main__':
    main()
