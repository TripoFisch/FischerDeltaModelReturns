"""Finite-volume graph with paired discharges on a coarsened 20 m bed."""

from dataclasses import dataclass

import numpy as np
from geometry import A0, CHANNELS, SHARE, W
from scipy import sparse
from scipy.sparse.csgraph import connected_components

from harness import TARGETS
from terrain import STEP, bed, component_wet, locate, positions

PORTALS = ((37400, 403500, 1220), (39400, 407430, 640), (39800, 409170, 600))


@dataclass
class WaveGrid:
    dx: int
    depth: np.ndarray
    area: np.ndarray
    storage: np.ndarray
    a: np.ndarray
    b: np.ndarray
    incidence: sparse.csc_matrix
    wet: np.ndarray
    portals: np.ndarray
    arm: np.ndarray
    aperture: np.ndarray
    site: np.ndarray
    width: np.ndarray
    north: np.ndarray
    hood: sparse.csr_matrix

    def summarize(self):
        return {
            "dx": self.dx,
            "n": len(self.storage),
            "edges": len(self.area),
            "connected": int(
                connected_components(
                    self.incidence @ self.incidence.T,
                    directed=False,
                    return_labels=False,
                )
            ),
            "storage_area_m2": self.storage.sum(),
            "min_effective_depth_m": self.depth.min(),
            "station_blocks": {
                k: int(j) for k, j in zip(TARGETS, self.site, strict=True)
            },
            "portals": {
                name: {
                    "cells": int((self.arm == j).sum()),
                    "net_aperture_m2": self.aperture[self.arm == j].sum(),
                    "transect_width_m": self.width[self.arm == j].sum(),
                    "clear_span_m": W[j],
                }
                for j, name in enumerate(CHANNELS)
            },
        }


def tangent(n, a, b, north, area):
    # Reconstruct the velocity component perpendicular to each hydraulic link.
    # First obtain a cell mean in each orientation, weighted by wetted area.
    pair = np.r_[a, b]
    orientation = north.astype(int)
    m = len(a)
    k = np.arange(m)
    cell = sparse.csr_matrix(
        (np.tile(area, 2), (pair + n * np.tile(orientation, 2), np.tile(k, 2))),
        shape=(2 * n, m),
    )
    total = cell @ np.ones(m)
    cell = sparse.diags(1.0 / np.where(total > 0, total, 1.0)) @ cell
    both = sparse.csr_matrix(
        (np.full(2 * m, 0.5), (np.tile(k, 2), pair + n * np.tile(1 - orientation, 2))),
        shape=(m, 2 * n),
    )
    return both @ cell


def aggregate(h, scale):
    rows, cols = h.shape
    n, m = rows // scale, cols // scale
    area = []
    length = []
    a = []
    b = []
    wet_area = (h > 0).reshape(n, scale, m, scale).sum(axis=(1, 3)) * STEP**2
    wet = wet_area > 0
    storage = wet_area[wet]
    index = np.full(wet.shape, -1, dtype=np.int32)
    index[wet] = np.arange(len(storage))
    for north in (False, True):
        z = h.T if north else h
        i = index.T if north else index
        face = np.minimum(z[:, scale - 1 : -1 : scale], z[:, scale::scale]).reshape(
            i.shape[0], scale, -1
        )
        section = STEP * face.sum(axis=1)
        width = STEP * (face > 0).sum(axis=1)
        ok = section > 0
        a.append(i[:, :-1][ok])
        b.append(i[:, 1:][ok])
        area.append(section[ok])
        length.append(width[ok])
    north = np.arange(len(a[0]) + len(a[1])) >= len(a[0])
    a, b, area, width = map(np.concatenate, (a, b, area, length))
    assert np.all(a >= 0) and np.all(b >= 0)
    return wet, index, storage, a, b, area, width, north


def mesh(dx):
    assert dx in (100, 200)
    scale = dx // STEP
    z, _ = bed()
    wet = component_wet(z)
    assert abs((wet.sum() * STEP**2) - 313794400) < 1.0
    h = np.pad(
        np.where(wet, -z, 0.0), ((0, (-z.shape[0]) % scale), (0, (-z.shape[1]) % scale))
    )
    wet_blocks, index, storage, a, b, area, length, north = aggregate(h, scale)
    assert storage.sum() == wet.sum() * STEP**2
    f = len(a)
    incidence = sparse.csc_matrix(
        (np.repeat([1.0, -1.0], f), (np.r_[a, b], np.tile(np.arange(f), 2))),
        shape=(len(storage), f),
    )
    assert (
        connected_components(
            incidence @ incidence.T, directed=False, return_labels=False
        )
        == 1
    )
    hood = tangent(len(storage), a, b, north, area)

    def block(site):
        i, j = locate(*site)
        assert h[i, j] > 0
        return index[i // scale, j // scale]

    site = np.array([block(positions()[k]) for k in TARGETS])
    aperture = []
    portals = []
    arm = []
    width = []
    for j, (x, y, w) in enumerate(PORTALS):
        cells = {}
        for offset in np.arange(-w / 2 + STEP / 2, w / 2, STEP):
            p = (x, y + offset)
            if h[locate(*p)] > 0:
                i = block(p)
                cells[i] = cells.get(i, 0) + STEP
        assert cells and sum(cells.values()) >= w * 0.7
        u = np.array(list(cells.values()))
        portals.extend(cells)
        arm.extend([j] * len(cells))
        aperture.extend(A0 * SHARE[j] * u / u.sum())
        width.extend(u)
    portals = np.array(portals)
    assert len(set(portals)) == len(portals) and set(portals).isdisjoint(site)
    assert abs(sum(aperture) - A0) < 1.0e-8
    return WaveGrid(
        dx,
        area / length,
        area,
        storage,
        a,
        b,
        incidence,
        wet_blocks,
        portals,
        np.array(arm),
        np.array(aperture),
        site,
        np.array(width),
        north,
        hood,
    )
