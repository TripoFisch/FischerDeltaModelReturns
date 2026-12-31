"""Lossless, timestep-selective access to FDF1 (see docs/format.md).

A field's physical values may not encode back to exactly the same int16 codes.
Leave bytes outside an explicit experiment untouched, including NaN payloads.
The canonical Rust reader is the independent check on the decoded values.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass
from io import BytesIO
from typing import BinaryIO

import numpy as np

MISSING = -32768
TRANSPORT = frozenset(("transport_psi_hi", "transport_psi_lo", "transport_bubble_hi", "transport_bubble_lo"))


@dataclass(frozen=True)
class Column:
    name: str
    unit: str
    at: int
    quantized: bool
    scale: float
    offset: float
    descriptor: int = -1

    @property
    def dtype(self):
        return np.dtype("<i2" if self.quantized else "<f4")

    def decode(self, raw: np.ndarray) -> np.ndarray:
        if not self.quantized:
            return raw
        # FDF uses double precision for the affine transform and rounds once.
        values = (self.offset + self.scale * raw.astype(np.float64)).astype(np.float32)
        values[raw == MISSING] = np.nan
        values.setflags(write=False)
        return values

    def encode(self, values: np.ndarray) -> np.ndarray:
        if not np.isfinite(values).all():
            raise ValueError("non-finite replacement")
        if not self.quantized:
            return values.astype(self.dtype)
        # Match f64::round for half steps. Never silently saturate an edit.
        q = (values.astype(np.float64) - self.offset) / self.scale
        code = np.copysign(np.floor(np.abs(q) + 0.5), q)
        if (np.abs(code) > 32767).any():
            raise ValueError(f"{self.name} outside the published encoding range")
        return code.astype(self.dtype)


@dataclass(frozen=True)
class Layout:
    reach: str
    version: int
    dims: int
    elements: int
    layers: int
    steps: int
    start: int
    stride: int
    columns: tuple[Column, ...]
    size: int

    @property
    def times(self) -> range:
        return range(self.start, self.start + self.steps * self.stride, self.stride)

    def raw(self, data, column: Column) -> np.ndarray:
        shape = (self.steps, self.layers, self.elements)
        return np.ndarray(shape, dtype=column.dtype, buffer=data, offset=column.at)

    def column(self, name: str) -> Column:
        for col in self.columns:
            if col.name == name:
                return col
        raise KeyError(name)

    def frame(self, data: bytes, index: int) -> dict[str, np.ndarray]:
        if not 0 <= index < self.steps or len(data) != self.size:
            raise ValueError("frame outside the FDF day")
        return {col.name: col.decode(self.raw(data, col)[index]) for col in self.columns}

    def replace_velocities(self, raw: bytes, u: np.ndarray, v: np.ndarray) -> bytes:
        """Make only the two velocities lossless. Preserve every other code.

        The FDF2 transport polynomials depend on the complete water field.
        Editing the nodal velocities alone would leave a stale second carrier.
        """
        if (self.version != 1 or len(raw) != self.size or layout(BytesIO(raw)) != self or
                any(c.name.startswith("transport_") for c in self.columns)):
            raise ValueError("velocity replacement requires a valid FDF1 day")
        header = bytearray(raw[:self.columns[0].at])
        parts = []
        for name, values in (("u", u), ("v", v)):
            col = self.column(name)
            if (col.descriptor < 0 or col.unit != "m/s" or values.dtype != np.dtype("<f4")
                    or values.shape != (self.steps, self.layers, self.elements)):
                raise ValueError("velocity type, unit or dimensions disagree")
            old = col.decode(self.raw(raw, col))
            if np.isinf(values).any() or not np.array_equal(np.isnan(values), np.isnan(old)):
                raise ValueError("velocity mask changed")
            struct.pack_into("<Bdd", header, col.descriptor, 0, 1., 0.)
        for col in self.columns:
            values = u if col.name == "u" else v if col.name == "v" else self.raw(raw, col)
            parts.append(values.tobytes())
        return bytes(header) + b"".join(parts)


def layout(stream: BinaryIO) -> Layout:
    """Read the small descriptor block only. Reject corrupt or partial days."""
    def read(n):
        block = stream.read(n)
        if len(block) != n:
            raise ValueError("truncated FDF header")
        return block

    def unpack(fmt):
        record = struct.Struct("<" + fmt)
        return record.unpack(read(record.size))

    def string():
        return read(unpack("H")[0]).decode("utf8")

    magic, major, minor = unpack("4sHH")
    if magic != b"FDF1" or major not in (1, 2) or minor != 0:
        raise ValueError("unrecognized FDF header")
    reach = string()
    dims, elements, layers, steps, start, stride, count = unpack("BIIIqIH")
    if (dims not in (1, 2, 3) or (dims < 3 and layers != 1)
            or min(elements, layers, steps, stride, count) <= 0):
        raise ValueError("invalid FDF dimensions or time axis")
    fields = {}
    for _ in range(count):
        name, unit = string(), string()
        descriptor = stream.tell()
        encoding, scale, offset = unpack("Bdd")
        if not name or name in fields or encoding not in (0, 1):
            raise ValueError("duplicate field or unknown FDF encoding")
        if encoding and not (np.isfinite(offset) and np.isfinite(scale) and scale > 0):
            raise ValueError("invalid quantization scale or offset")
        fields[name] = unit, bool(encoding), scale, offset, descriptor
    transport = {name for name in fields if name.startswith("transport_")}
    carrier = {"u": "m/s", "v": "m/s", "level": "m"}
    if (major == 1 and transport) or (major == 2 and
            (dims != 2 or transport != TRANSPORT or
             any(fields[n][:2] != ("m3/s", False) for n in transport) or
             any(n not in fields or fields[n][0] != u for n, u in carrier.items()))):
        raise ValueError("invalid compatible transport field set")
    position = stream.tell()
    columns = []
    for name, (unit, quantized, scale, offset, descriptor) in fields.items():
        col = Column(name, unit, position, quantized, scale, offset, descriptor)
        columns.append(col)
        position += elements * layers * steps * col.dtype.itemsize
    if stream.seek(0, 2) != position:
        raise ValueError("FDF data size disagrees with the header")
    return Layout(reach, major, dims, elements, layers, steps, start, stride, tuple(columns), position)
