"""Independent daily flow streams. Channels, openings and external columns keep distinct IDs."""

import struct
import zlib

import numpy as np

HEADER = struct.Struct("<4sBBqII")
MODES = ("sample", "full", "flat", "slope", "limited", "curve")


def array_bytes(x, plane):
    # Keep the temporal samples together for each feature.
    raw = np.ascontiguousarray(x, dtype="<f4").view("u1").reshape(-1, 4)
    return (raw.T if plane else raw).tobytes()


def reconstruct(mean, tilt, curve=False):
    q = np.repeat(mean[:, None, :], 3, axis=1)
    if tilt:
        delta = (mean[2:].astype(float) - mean[:-2]) / 6
        # For a quadratic, one third of the five-minute curvature
        # corrects both ends. Subtract twice that from the middle.
        offset = (
            (mean[2:].astype(float) + mean[:-2] - 2.0 * mean[1:-1]) / 54
            if curve
            else 0.0
        )
        q[1:-1, 0] = mean[1:-1] - delta + offset
        q[1:-1, 1] = mean[1:-1] - 2 * offset
        q[1:-1, 2] = mean[1:-1] + delta + offset
    return q


def encode(v, flags, ids, t, mode, plane):
    n, _, p = v.shape
    buf = bytearray(HEADER.pack(b"QTR1", MODES.index(mode), int(plane), t, n, p))
    buf.extend(np.asarray(ids, dtype="<u4").tobytes())
    if mode == "sample":
        buf.extend(array_bytes(v[:, -1, :].T, plane))
    elif mode == "full":
        buf.extend(array_bytes(v.transpose(2, 0, 1), plane))
    else:
        buf.extend(np.packbits(flags.T).tobytes())
        buf.extend(array_bytes(v.mean(axis=1).T[~flags.T], plane))
        buf.extend(array_bytes(v.transpose(2, 0, 1)[flags.T], plane))
    return zlib.compress(buf, 1)


def decode(packet):
    data = zlib.decompress(packet)
    magic, code, plane, t, n, p = HEADER.unpack_from(data)
    if (
        magic != b"QTR1"
        or plane > 1
        or code >= len(MODES)
        or not 0 < n <= 96
        or not 0 < p <= len(data) // 4
    ):
        raise ValueError("invalid transfer header")
    mode = MODES[code]
    offset = HEADER.size
    ids = np.frombuffer(data, dtype="<u4", count=p, offset=offset)
    offset += 4 * p
    if np.any(ids[1:] <= ids[:-1]):
        raise ValueError("unsorted feature IDs")

    def take(k):
        nonlocal offset
        x = np.frombuffer(data, dtype="u1", count=k * 4, offset=offset)
        offset += k * 4
        if plane:
            x = x.reshape(4, k).T.copy()
        return x.view("<f4").ravel()

    if mode == "full":
        q = take(n * p * 3).reshape(p, n, 3).transpose(1, 2, 0)
    elif mode == "sample":
        q = take(n * p).reshape(p, n).T[:, None, :]
    else:
        nb = (n * p + 7) // 8
        flags = (
            np.unpackbits(
                np.frombuffer(data, dtype="u1", count=nb, offset=offset), count=n * p
            )
            .astype(bool)
            .reshape(p, n)
        )
        offset += nb
        k = int(flags.sum())
        mean = np.empty((p, n), dtype="f4")
        mean[~flags] = take(n * p - k)
        detail = take(3 * k).reshape(k, 3)
        mean[flags] = detail.mean(axis=1, dtype=np.float64)
        q = reconstruct(mean.T, mode != "flat", mode == "curve")
        q.transpose(2, 0, 1)[flags] = detail
    if offset != len(data) or not np.isfinite(q).all():
        raise ValueError("invalid transfer payload")
    return t, ids, q
