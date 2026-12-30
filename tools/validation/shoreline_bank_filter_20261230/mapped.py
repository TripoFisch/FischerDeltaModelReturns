"""Pack mapped shorelines and remove only lines that are interior to mapped water."""

import numpy as np
import shapely as sh


def edges(parts):
    rings, owner = sh.get_rings(parts, return_index=True)
    xy, ix = sh.get_coordinates(rings, return_index=True)
    keep = (ix[1:] == ix[:-1]) & (xy[1:] != xy[:-1]).any(axis=1)
    packet = np.column_stack([xy[:-1][keep], xy[1:][keep]])
    first = np.r_[True, owner[1:] != owner[:-1]]
    row = ix[:-1][keep]
    left = (sh.is_ccw(rings) == first)[row]
    return packet, left, first[row]


def keys(edges):
    rev = (edges[:, 0] > edges[:, 2]) | (
        (edges[:, 0] == edges[:, 2]) & (edges[:, 1] > edges[:, 3])
    )
    sorted_edges = edges.copy()
    sorted_edges[rev] = np.roll(sorted_edges[rev], 2, axis=1)
    sorted_edges[sorted_edges == 0] = 0
    return np.ascontiguousarray(sorted_edges).view("V32").ravel(), rev


def banks(parts, union):
    valid = sh.is_valid(parts)
    original, l, _ = edges(parts[valid])
    flagged = edges(parts[~valid])[0] if not valid.all() else original[:0]
    boundary, _, outer = edges(sh.get_parts(union))
    key, rev = keys(original)
    idx, first, inverse = np.unique(key, return_index=True, return_inverse=True)
    side = np.where(l ^ rev, 1, 2).astype(np.uint8)
    sides = np.zeros(len(idx), dtype=np.uint8)
    np.bitwise_or.at(sides, inverse, side)
    return (
        {
            "raw": np.vstack([original, flagged]),
            "single": np.vstack([original[first], flagged]),
            "opposite": np.vstack([original[first[sides != 3]], flagged]),
            "exposed": np.vstack([boundary, flagged]),
        },
        boundary,
        outer,
        len(flagged),
    )
