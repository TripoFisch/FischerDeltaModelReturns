import hashlib
import zlib

import pytest

from extra_hours import encode, verify


def unpack(body, proof=True, token='a', damaged=False):
    packet = zlib.compress(encode(body))
    digest = hashlib.sha256(packet).hexdigest()
    return verify(packet+b'x' if damaged else packet, digest, 100, token, lambda *_: proof)


def sample():
    return dict(format=1, step=3600, issue=100, token='a',
                rows={'live': [[7, [[49, 0.31, None], [50, 0.23, 0.18]]]],
                      'live:ours': [[1, [[52, 0.34, None]]]]})


def test_round_trip():
    assert unpack(sample()) == sample()


@pytest.mark.parametrize('option', [{'proof':False}, {'token':'b'}, {'damaged':True}])
def test_bad_receipt_or_bytes(option):
    with pytest.raises(ValueError):
        unpack(sample(), **option)


@pytest.mark.parametrize('hour', [42,48,49,54,337])
def test_only_additional_unambiguous_hours(hour):
    value = sample()
    value['rows']['live'][0][1][1][0] = hour
    with pytest.raises(ValueError):
        unpack(value)
