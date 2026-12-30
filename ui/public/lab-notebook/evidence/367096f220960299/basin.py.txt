"""Solve a short bank donor and its receiving node with the same tracer flux."""

from __future__ import annotations

import numpy as np


def route_thin_banks(
    basins, coupled, concentration, node_c, node_in, other_load, dt, step, count
):
    """Implicit upwind balance for basins that can drain within the substep.

    Keep the exact starting inventory, including zero. The diagonal uses
    starting water plus incoming volume, equal by water continuity to
    ending water plus outgoing volume. All outgoing faces then see one
    concentration. Junction rows mix this same return with other loads.
    Only nodes accepting a return need to be unknowns.
    """
    from scipy.sparse import csr_matrix

    nodes = np.unique(
        np.concatenate([basins[j][0].bank_node[basins[j][2] < 0] for j in coupled])
    )
    node_index = np.full(len(node_c), -1, dtype=int)
    node_index[nodes] = np.arange(nodes.size)
    diag = [dt * node_in[nodes]]
    rhs = [dt * other_load[nodes]]
    rows, cols, values = [], [], []
    offset = len(nodes)
    slices = {}
    for j in coupled:
        basin, flows, bank, start, end, _ = basins[j]
        n = basin.cells
        water = start + (end - start) * (step / count)
        mass = water * concentration[j]
        give = np.where(flows > 0, basin.face_a, basin.face_b)
        take = np.where(flows > 0, basin.face_b, basin.face_a)
        moved = dt * np.abs(flows)
        supplied = water + np.bincount(take, moved, n)
        cells = basin.bank_cell
        ports = node_index[basin.bank_node]
        supplied += np.bincount(cells, dt * np.maximum(bank, 0.0), n)
        known = (bank > 0) & (ports < 0)
        mass += np.bincount(
            cells[known], dt * bank[known] * node_c[basin.bank_node[known]], n
        )
        # Zero supply fixes a label only. It cannot contribute tracer.
        dry = supplied == 0
        supplied[dry], mass[dry] = 1.0, concentration[j][dry]
        diag.append(supplied)
        rhs.append(mass)
        draw, fill = bank < 0, (bank > 0) & (ports >= 0)
        rows.extend([offset + take, ports[draw], offset + cells[fill]])
        cols.extend([offset + give, offset + cells[draw], ports[fill]])
        values.extend([-moved, dt * bank[draw], -dt * bank[fill]])
        slices[j] = slice(offset, offset + n)
        offset += n

    ids = np.arange(offset)
    matrix = csr_matrix(
        (
            np.concatenate(diag + values),
            (np.concatenate([ids, *rows]), np.concatenate([ids, *cols])),
        ),
        shape=(offset, offset),
    )
    labels = [node_c[nodes], *(concentration[j] for j in coupled)]
    solved = solve_balance(matrix, np.concatenate(rhs), labels)
    node_c[nodes] = solved[: len(nodes)]
    for j in coupled:
        concentration[j] = solved[slices[j]].copy()


def solve_balance(matrix, mass, labels):
    """Solve the mix and retain a label in any isolated, empty circulation.

    Substep flows can sum to a closed circuit even when all its cells
    start and finish dry. Such a component has no salt, no incoming
    water and no unique concentration. It must not poison other cells
    or acquire an artificial inventory just to make the matrix invertible.
    """
    import warnings

    from scipy.sparse.csgraph import connected_components
    from scipy.sparse.linalg import MatrixRankWarning, spsolve

    with warnings.catch_warnings():
        warnings.simplefilter("error", MatrixRankWarning)
        try:
            values = spsolve(matrix, mass)
        except MatrixRankWarning:
            matrix.eliminate_zeros()
            _, group = connected_components(matrix, directed=False)
            # A balance with no initial or exterior supply has zero row
            # sums. Zero column sums also rule out storage and export.
            without_source = (
                (np.asarray(matrix.sum(axis=1)).ravel() == 0)
                & (np.asarray(matrix.sum(axis=0)).ravel() == 0)
                & (mass == 0)
            )
            keep = np.bincount(group, ~without_source)[group] > 0
            if keep.all():
                raise
            values = np.concatenate(labels)
            if keep.any():
                values[keep] = spsolve(matrix[keep][:, keep], mass[keep])
    if not np.isfinite(values).all():
        raise ValueError("non-finite concentration in flooded area")
    return values
