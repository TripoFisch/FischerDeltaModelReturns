"""Independent hand-computed format-boundary checks; no source model required."""
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from datetime import datetime

from parse_usgs import FormatError, Reader, ensembles, utc_clock


def sample(unit='cm', reference='BT', sentinel=False):
    b='2 50 90 50 0 2 3 10 11 12 13 100 4'
    if sentinel:
        b='2 -32768 -32768 -32768 0 2 3 255 11 12 13 0 2147483647'
    return ('note one\nnote two\n50 25 61 1 1 20 1\n'
            '16 6 23 9 21 51 30 68 5 -1 -2 368 16\n'
            '10 20 30 40 5 6 7 90.09 8 9 10 11\n'
            '12 13 14 15 16\n'
            '37.8 -122.4 1 2 3\n'
            '4 5 6 7 8 9 10 1.5 2.5\n'
            f'1 {unit} {reference} dB 0.44 0.157\n{b}\n').encode()


def decode(raw, evidence=None):
    return list(ensembles(Reader(io.BytesIO(raw),'fixture'), evidence))


class ParserBoundaryTests(unittest.TestCase):
    def test_mixed_metric_units_and_preserved_originals(self):
        e=decode(sample())[0]
        self.assertEqual(e['bins'][0]['east_m_s'],.5)
        self.assertEqual(e['bins'][0]['depth_m'],2)
        self.assertEqual(e['navigation_velocity_m_s'],[1,2])
        self.assertEqual(e['reference_velocity_m_s'],[.1,.2,.3,.4])
        self.assertEqual(e['bins'][0]['cell_interval_m'],[1.75,2.25])
        self.assertEqual(e['raw_bins'][0][3],50)
        self.assertEqual(e['ensembles_averaged'],5)
        self.assertIsNone(e['averaging_interval_seconds'])
        self.assertIsNone(e['clock_utc'])
        self.assertEqual(e['discharge_m3_s']['measured_middle'],4)
        self.assertEqual(e['discharge_m3_s']['estimated_end_shore'],9)

    def test_feet_discharges_and_reference(self):
        e=decode(sample('ft','GGA'))[0]
        self.assertAlmostEqual(e['bins'][0]['east_m_s'],15.24)
        self.assertAlmostEqual(e['bins'][0]['depth_m'],.6096)
        self.assertAlmostEqual(e['discharge_m3_s']['measured_middle'],4*.3048**3)
        self.assertEqual(e['velocity_reference'],'GGA')

    def test_field_specific_sentinels_preserve_valid_zero(self):
        e=decode(sample(sentinel=True))[0]
        b=e['bins'][0]
        self.assertIsNone(b['east_m_s']);self.assertEqual(b['north_m_s'],0)
        self.assertIsNone(b['backscatter'][0]);self.assertIsNone(b['discharge_m3_s'])
        self.assertEqual(b['percent_good'],0)
        self.assertEqual(e['raw_bins'][0][3],-32768)

    def test_navigation_sentinel_is_invalid(self):
        e=decode(sample().replace(b'37.8 -122.4',b'30000 30000'))[0]
        self.assertFalse(e['navigation_valid']);self.assertIsNone(e['latitude'])

    def test_fixed_pst_is_not_summer_dst(self):
        local=datetime(2016,6,23,9,21,51,300000)
        self.assertIsNone(utc_clock(local,{'status':'unverified','offset_seconds':-28800}))
        self.assertEqual(utc_clock(local,{'status':'verified','offset_seconds':-28800}), '2016-06-23T17:21:51.300000+00:00')

    def test_truncation_and_missing_columns_rejected(self):
        with self.assertRaisesRegex(FormatError,'unexpected EOF'):
            decode(sample().rsplit(b'\n',2)[0]+b'\n')
        with self.assertRaisesRegex(FormatError,'expected 5 fields'):
            decode(sample().replace(b'37.8 -122.4 1 2 3',b'37.8 -122.4 1 2'))

    def test_whitespace_at_complete_ensemble_boundary_is_counted(self):
        r=Reader(io.BytesIO(sample()+b'\r\n \n'),'fixture')
        self.assertEqual(len(list(ensembles(r))),1)
        self.assertEqual(r.blank_ensemble_boundary_lines,2)
        self.assertEqual(r.bytes,len(sample()+b'\r\n \n'))

    def test_unknown_unit_rejected(self):
        with self.assertRaisesRegex(FormatError,'unsupported scaling'):
            decode(sample('m'))

    def test_empty_configuration_section_rejected(self):
        with self.assertRaisesRegex(FormatError,'no complete ensemble'):
            decode(b'\n\n50 25 61 1 1 20 1\n')

    def test_zero_averaging_count_rejected(self):
        with self.assertRaisesRegex(FormatError,'averaging count'):
            decode(sample().replace(b'68 5 -1',b'68 0 -1'))

    def test_concatenated_section_retains_section_and_configuration(self):
        second=sample().replace(b'note one\nnote two',b'\n').replace(b'50 25 61',b'100 25 61')
        rows=decode(sample()+second)
        self.assertEqual([r['section'] for r in rows],[1,2])
        self.assertEqual(rows[1]['bins'][0]['cell_interval_m'],[1.5,2.5])


if __name__=='__main__':unittest.main()
