import hashlib
import json
from urllib.parse import parse_qs, urlsplit

import pytest

from fdmr_adapters import swot
from fdmr_store import Store


def test_hydrocron_csv_keeps_good_and_suspect_passes_and_drops_fill():
    csv = "reach_id,time_str,wse,width,reach_q,wse_units,width_units\n" \
          "1,2026-10-01T11:35:19Z,7.0,45.7,1,m,m\n" \
          "1,2026-10-02T00:49:47Z,6.5,51.5,2,m,m\n" \
          "1,2026-10-03T00:00:00Z,-999999999999,60.0,0,m,m\n" \
          "1,no_data,-999999999999,-999999999999,3,m,m\n"
    got = swot.parse(csv)
    assert [v.value for v in got["width"]] == [45.7, 60.0]
    assert [v.value for v in got["wse"]] == [7.0]
    assert [swot.quality(v.qualifier) for v in got['width']] == ['suspect', 'good']
    assert swot.quality(None) == 'unknown'


def test_swot_rejects_nonfinite_unknown_qc_wrong_units_and_naive_time():
    text = ('time_str,wse,width,slope,reach_q,wse_units,width_units,slope_units\n'
            '2026-10-01T00:00:00Z,nan,inf,-0.001,0,m,m,m/m\n'
            '2026-10-02T00:00:00Z,7,8,0.01,-1,m,m,m/m\n'
            '2026-10-03T00:00:00Z,7,8,0.01,0,ft,ft,m/km\n'
            '2026-10-04T00:00:00,7,8,0.01,0,m,m,m/m\n')
    got = swot.parse(text)
    assert got['width'] == got['wse'] == []
    assert [v.value for v in got['slope']] == [-.001]
    assert all(not rows for rows in swot.parse('').values())


def test_swot_preserves_quoted_provenance_uncertainty_and_source_hash():
    text = ('time_str,wse,width,reach_q,wse_units,width_units,wse_u,granuleUR\n'
            '2026-10-01T00:00:00Z,7,80,1,m,m,0.4,"granule,with,commas"\n')
    got = swot.parse(text, collection=swot.COLLECTION)
    meta = json.loads(got['wse'][0].qualifier)
    assert meta['source_fields']['granuleUR'] == 'granule,with,commas'
    assert meta['source_fields']['wse_u'] == '0.4'
    assert meta['csv_sha256'] == hashlib.sha256(text.encode()).hexdigest()
    assert meta['vertical_reference'] == 'EGM2008 mean-tide'
    assert meta['averaging_interval'] is None
    assert meta['unit_verified']


def test_swot_conflicting_same_time_passes_need_explicit_selection():
    text = ('time_str,wse,width,reach_q,wse_units,width_units\n'
            '2026-10-01T00:00:00Z,7,80,0,m,m\n'
            '2026-10-01T00:00:00Z,8,80,0,m,m\n')
    with pytest.raises(ValueError, match='conflicting'):
        swot.parse(text)


def test_swot_explicit_source_identity_mismatch_is_not_stored():
    text = 'reach_id,collection_shortname,time_str,wse,reach_q,wse_units\n2,wrong-product,2026-10-01T00:00:00Z,7,0,m\n'
    with pytest.raises(ValueError, match='reach differs'):
        swot.parse(text, expected_reach='1')
    with pytest.raises(ValueError, match='collection differs'):
        swot.parse(text, collection=swot.COLLECTION)


def test_swot_fetch_pins_product_and_retains_csv(tmp_path):
    text = 'time_str,wse,width,reach_q,wse_units,width_units\n2026-10-01T00:00:00Z,7,80,0,m,m\n'
    class Client:
        def get_json(self, url):
            query = parse_qs(urlsplit(url).query)
            assert query['collection_name'] == [swot.COLLECTION]
            assert 'wse_u' in query['fields'][0]
            return {'results': {'csv': text}}
    with_store = Store(tmp_path / 'store.sqlite')
    assert swot.SwotAdapter(with_store, Client()).fetch('1', '2026-10-01T00:00:00Z', '2026-10-02T00:00:00Z') == 2
    assert next((tmp_path / 'swot').glob('*.csv')).read_bytes() == text.encode()
    value = with_store.values(swot.SOURCE, '1', 'wse', 0, 2**62)[0]
    assert swot.quality(value.qualifier) == 'good'
    assert not list((tmp_path / 'swot').glob('*.tmp'))
    next((tmp_path / 'swot').glob('*.csv')).write_text('incomplete')
    with pytest.raises(ValueError, match='content hash'):
        swot.SwotAdapter(with_store, Client()).fetch('1', '2026-10-01T00:00:00Z', '2026-10-02T00:00:00Z')
    with_store.close()


@pytest.mark.parametrize('revision', ['8,81,3,m,m', '-999999999999,81,0,m,m', '8,81,0,ft,m'])
def test_swot_bad_fill_or_unit_revision_retracts_old_height(tmp_path, revision):
    header = 'time_str,wse,width,reach_q,wse_units,width_units\n'
    replies = [header + '2026-10-01T00:00:00Z,7,80,0,m,m\n',
               header + '2026-10-01T00:00:00Z,' + revision + '\n']
    class Client:
        def get_json(self, url):
            return {'results': {'csv': replies.pop(0)}}
    store = Store(tmp_path / 'store.sqlite')
    adapter = swot.SwotAdapter(store, Client())
    adapter.fetch('1', '2026-10-01T00:00:00Z', '2026-10-02T00:00:00Z')
    adapter.fetch('1', '2026-10-01T00:00:00Z', '2026-10-02T00:00:00Z')
    assert not store.values(swot.SOURCE, '1', 'wse', 0, 2**62, present=True)
    row = store.values(swot.SOURCE, '1', 'wse', 0, 2**62)[0]
    assert row.value is None and json.loads(row.qualifier)['excluded']
    assert len(list((tmp_path / 'swot').glob('*.csv'))) == 2
    store.close()


@pytest.mark.parametrize('raw_q', ['-999999999999', '-1', '', 'nan', 'inf', '0.5', 'not-a-flag', None])
def test_swot_unknown_quality_revision_retracts_old_values_and_retains_raw_flag(tmp_path, raw_q):
    header = 'time_str,wse,width,reach_q,wse_units,width_units\n'
    good = header + '2026-10-01T00:00:00Z,7,80,0,m,m\n'
    revision = (header + f'2026-10-01T00:00:00Z,8,81,{raw_q},m,m\n' if raw_q is not None else
                'time_str,wse,width,wse_units,width_units\n2026-10-01T00:00:00Z,8,81,m,m\n')
    assert all(not rows for rows in swot.parse(revision).values())
    replies = [good, revision]

    class Client:
        def get_json(self, url):
            return {'results': {'csv': replies.pop(0)}}

    store = Store(tmp_path / 'store.sqlite')
    try:
        adapter = swot.SwotAdapter(store, Client())
        adapter.fetch('1', '2026-10-01T00:00:00Z', '2026-10-02T00:00:00Z')
        adapter.fetch('1', '2026-10-01T00:00:00Z', '2026-10-02T00:00:00Z')
        for field in ('wse', 'width'):
            assert not store.values(swot.SOURCE, '1', field, 0, 2**62, present=True)
            row = store.values(swot.SOURCE, '1', field, 0, 2**62)[0]
            meta = json.loads(row.qualifier)
            assert row.value is None and meta['reach_q'] is None
            assert meta['reach_q_raw'] == raw_q
            assert meta['excluded'] == ['unknown_quality']
            assert swot.quality(row.qualifier) == 'unknown'
    finally:
        store.close()
