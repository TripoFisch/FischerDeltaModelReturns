"""Estimate prior salt inventories on geometry and time-averaged transport graphs."""

from water_weights import (
    DT,
    NT,
    SCR,
    csr_matrix,
    design,
    digest,
    history,
    links,
    np,
    save,
    sys,
    transition,
)
from mud_ground import grounds
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components
from carry_run import run


def conductance(st):
    w, _, g, i = st[:4]
    pairs = links(g.net)
    n = len(g.net.channel_of)
    summary = {"rounding": 0.0, "substeps": 0}
    v = (w.volume[i - NT : i + 1].astype(float) / g.net.n)[:, g.net.channel_of]
    outside = np.zeros(n)
    losses = np.zeros(n)
    transfer = csr_matrix((n, n))
    residual = 0.0
    for j in range(NT):
        sequence = list(transition(w, g, i - NT + j + 1, pairs, summary))
        old = v[j]
        for m, P in enumerate(sequence, 1):
            new = v[j] + (v[j + 1] - v[j]) * m / len(sequence)
            raw = diags(new) @ P
            out = old - np.asarray(raw.sum(0)).ravel()
            inn = new - np.asarray(raw.sum(1)).ravel()
            # The passive map normalizes overfilled rows on stored single-precision
            # flow. Retain the corresponding numerical loss at the source.
            residual = max(residual, (-out / old).max(), (-inn / new).max())
            outside += np.maximum(0.0, inn)
            losses += np.maximum(0.0, out)
            raw.setdiag(0.0)
            raw.eliminate_zeros()
            transfer = transfer + raw
            old = new
    T = NT * DT
    summary.update(
        n=n,
        uncertainty=residual,
        external=float(outside.sum() / T),
        lost=float(losses.sum() / T),
    )
    assert residual < 1.0e-6
    return transfer / T, outside / T, losses / T, v.mean(0), summary


def weights(D, leak, anchor):
    n = len(leak)
    degree = np.asarray(D.sum(1)).ravel() + leak
    L = diags(degree) - D
    k, comp = connected_components(D, directed=False)
    probe = np.zeros((n, len(anchor)))
    probe[anchor, np.arange(len(anchor))] = 1
    free = np.flatnonzero(np.isin(comp, comp[anchor]) & (~probe.any(1)))
    A = L[free, :].tocsc()
    probe[free, :] = spsolve(A[:, free], (-A @ probe))
    assert np.max(np.abs(A @ probe) / np.maximum(degree[free, None], 1.0e-10)) < 1.0e-7
    assert (
        np.isfinite(probe).all()
        and probe.min() > -1.0e-7
        and np.max(probe.sum(1)) < 1.0000001
    )
    return probe.clip(0, 1)


def prepare(c):
    st, _ = history(c)
    w, _, g, i, _, tr, clock, given, held, hist, reading = st
    cell, j, valid, r, bound = design(st, c)
    allow = valid.any(0)
    with np.load(SCR / (c + "-prelocation.npz")) as p:
        y = p["points"]
        np.testing.assert_array_equal(clock[i - NT : i + 1], p["t"])
    assert y.shape == valid.shape and sorted(cell[allow]) == sorted(set(cell[allow]))
    # Independent western and excluded readings are never loaded here.
    residual = np.where(valid[:, allow], r["point"][:, allow], np.nan)
    take = lambda d: np.nanmean(np.where(valid[:, allow], d[:, allow], np.nan), axis=0)
    ave = np.nanmean(residual, axis=0)
    med = np.nanmedian(residual, axis=0)
    scatter = np.nanmedian(abs(residual - med), axis=0)
    threshold = 0.03 * take(reading)
    low = np.sign(ave) * np.maximum(abs(ave) - threshold, 0)
    noise = np.sign(med) * np.maximum(abs(med) - scatter, 0)
    # Direction is defined by the sign in that reach. Opposite phases
    # must both be sampled. No conditional filter touches verification.
    q = w.flow[i - NT : i + 1, j[allow]].mean(2)
    agreement = np.ones(len(ave), bool)
    for side in [1, -1]:
        subset = (side * q > 0) & np.isfinite(residual)
        den = subset.sum(0)
        v = np.where(subset, residual, 0.0).sum(0) / np.maximum(1, den)
        agreement &= (den >= 12) & (np.sign(v) == np.sign(ave))
    lim = bound[allow]
    start = take(y)
    log = np.log1p(np.clip(ave / np.maximum(start, 1.0e-9), -0.999, 100.0))
    assert np.isfinite(log).all()
    anchor = cell[allow]
    a = grounds(st, np.array([], int), anchor, np.ones(len(anchor), bool))
    transfer, inn, out, vol, proof = conductance(st)
    sym = 0.5 * (transfer + transfer.T)
    leakage = 0.5 * (inn + out)
    gfree = weights(sym, leakage, anchor)
    life = vol / (NT * DT)
    early = weights(sym, leakage + 2 * life, anchor)
    middle = weights(sym, leakage + life, anchor)
    late = weights(sym, leakage + 0.5 * life, anchor)
    down = weights(transfer, inn + life, anchor)
    up = weights(transfer.T.tocsr(), out + life, anchor)
    mix = 0.5 * (up + down)

    def pair(A, x):
        return np.array([A @ x, A.sum(1)])

    def frac(A):
        return np.array([tr.c * np.expm1(A @ log), A.sum(1)])

    with np.load(SCR / (c + "-resist.npz")) as z:
        ref = z["controlcloud"]
    options = {
        "anchored": pair(a, ave),
        "anchormed": pair(a, med),
        "anchorhalf": 0.5 * pair(a, ave),
        "fluxunbound": pair(gfree, ave),
        "fluxshort": pair(early, ave),
        "fluxone": pair(middle, ave),
        "fluxlong": pair(late, ave),
        "fluxdown": pair(down, ave),
        "fluxup": pair(up, ave),
        "fluxmix": pair(mix, ave),
        "fluxratio": frac(mix),
        "fluxboth": pair(mix, agreement * ave),
        "fluxnoise": pair(mix, noise),
        "fluxscale": pair(mix, low),
        "fluxcloud": 0.5 * (pair(mix, ave) + ref),
        "fluxrobust": 0.5 * (pair(mix, noise) + ref),
    }
    proof.update(
        tag=c,
        eligible=int(allow.sum()),
        ebb_and_flood=int(agreement.sum()),
        issue=int(clock[i]),
        shapes={},
        starting_points=[
            dict(
                name=given[k][0],
                cell=int(cell[k]),
                average=float(ave[t]),
                median=float(med[t]),
                noise=float(scatter[t]),
                limit=float(lim[t]),
                scale=float(threshold[t]),
                logratio=float(log[t]),
                agreement=bool(agreement[t]),
            )
            for t, k in enumerate(np.flatnonzero(allow))
        ],
    )
    for name, x in options.items():
        assert np.isfinite(x).all() and x[1].min() >= 0 and x[1].max() <= 1.000001
        proof["shapes"][name] = dict(
            digest=digest(list(x)),
            coverage=float(vol @ x[1] / vol.sum()),
            largest=float(abs(x[0]).max()),
        )
    d = SCR / "regional"
    d.mkdir(exist_ok=True)
    np.savez_compressed(d / (c + "-weights.npz"), **options)
    save(c + "-regional-predictors.json", proof)
    print(c, proof["eligible"], proof["uncertainty"], proof["ebb_and_flood"])


if __name__ == "__main__":
    if len(sys.argv) == 2:
        prepare(sys.argv[1])
    else:
        run(sys.argv[1], sys.argv[2:], "regional")
