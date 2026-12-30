"""Two separate modifications to end storage in a linearized momentum solve."""
import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import splu

from shear import DT, G, coefficients, incidence


def distributed(capacity, up, down, gradient_change):
    # The consistent (2,1;1,2) mass matrix differs from the original
    # diagonal by a signed exchange. It does not acquire extra area.
    transfer = capacity * (gradient_change + up - down) / 6
    return 0.5 * capacity * up - transfer, 0.5 * capacity * down + transfer


def dynamic(capacity, mass, end_head, previous_level, fill, previous_fill):
    # Filling has half its source at each port, with added inertance M/12.
    rate = capacity / (1 + capacity * mass / 12)
    change = rate * (end_head - previous_level - mass / 12 * (fill - previous_fill))
    return change, previous_level + change / capacity


def solve(net, original, picks, filling, slope, kind, shear, *, allowed=None, track=None):
    B, lumped, free, cap = incidence(net)
    D = B.T.tocsr()
    H = 0.5 * abs(B)
    M, drag, beta, weight = coefficients(net)
    K = M * beta if shear else np.zeros_like(M)
    y = 1 / (M + drag + K * weight)
    C = cap * 2 / DT
    assert np.all(C > 0)
    # A disabled section retains its original half-area at each node.
    active = np.ones_like(C, dtype=bool) if allowed is None else np.asarray(allowed, bool)
    if kind == "distributed":
        matrix = diags(lumped) - B @ diags(active * C / 6) @ D
    elif kind == "dynamic":
        rate = C / (1 + C * M / 12)
        rate *= active
        matrix = H @ diags(rate) @ H.T + diags(H @ (C * ~active))
    else:
        assert kind == "lumped"
        matrix = diags(lumped)
    invert = splu((B @ diags(y) @ D + matrix).tocsc()).solve
    u, v = net["start"], net["end"]
    f = net["fractions"]
    head = np.zeros(free.shape)
    q = np.zeros_like(M)
    z = np.zeros_like(M)
    lag = original[0].copy()
    prev = filling[0].copy()
    water = level_error = net_error = momentum = peak = 0.
    work = loss = 0.
    idle = H @ (C * ~active)
    out = np.empty(((len(original) - 1) // 3, len(picks), 2))
    for i in range(1, len(original)):
        prior = head[free]
        memory = y * (M * q - K * weight * (original[i] - lag))
        rhs = -(B @ memory)
        if kind == "dynamic":
            rhs += idle * prior + H @ (rate * (z + M / 12 * (filling[i] - prev)))
        else:
            rhs += matrix @ prior
            if kind == "distributed":
                gradient = slope[i] - slope[i - 1]
                rhs += B @ (C / 6 * gradient * active)
        new = invert(rhs)
        dh = np.zeros_like(head)
        dh[free] = new - prior
        head[free] = new
        drop = D @ new
        change = memory + y * drop
        if kind == "dynamic":
            average = H.T @ new
            delta, newz = dynamic(C, M, average, z, filling[i], prev)
            s = filling[i] + delta
            pressure = (s - prev) * (M / 12) * active
            level_error = max(level_error, float(abs((newz + pressure - average) * active).max()))
            work += pressure @ s
            loss += 0.5 * pressure @ (s - prev)
            left = np.where(active, delta / 2, 0.5 * C * dh[u])
            right = np.where(active, delta / 2, 0.5 * C * dh[v])
            delta = np.where(active, delta, left + right)
            z = newz
            prev = s
        else:
            if kind == "distributed":
                left, right = distributed(C, dh[u], dh[v], gradient)
                left = np.where(active, left, 0.5 * C * dh[u])
                right = np.where(active, right, 0.5 * C * dh[v])
            else:
                left, right = 0.5 * C * dh[u], 0.5 * C * dh[v]
            delta = 0.5 * C * (dh[u] + dh[v])
        # Reconstruct both ports independently of the reduced matrix.
        start_flux = change + left
        end_flux = change - right
        credit = np.bincount(u, weights=start_flux, minlength=len(head))
        credit -= np.bincount(v, weights=end_flux, minlength=len(head))
        water = max(water, float(abs(credit[free]).max()))
        net_error = max(net_error, float(abs(credit[~free].sum() - delta.sum())))
        total = original[i] + change
        shift = total - lag
        diff = weight * shift
        pressure = K * diff
        residual = M * (change - q) + drag * change + pressure - drop
        momentum = max(momentum, float(abs(residual).max()))
        work += pressure @ total
        loss += pressure @ (shift - 0.5 * diff)
        lag += diff
        q = change
        peak = max(peak, float(abs(new).max()))
        if track is not None:
            track(i, head)
        if i % 3 == 0:
            current = out[i // 3 - 1]
            current[:, 0] = (1 - f) * start_flux[picks] + f * end_flux[picks]
            current[:, 1] = (1 - f) * head[u[picks]] + f * head[v[picks]]
    stored = 0.5 * K @ ((lag - original[0]) * (lag + original[0]))
    if kind == "dynamic":
        stored += (active * M / 24) @ ((prev - filling[0]) * (prev + filling[0]))
    closure = float(abs(work - loss - stored) / max(1., abs(work), abs(stored), abs(loss)))
    assert np.isfinite(out).all()
    assert loss >= 0 and closure < 1e-9 and water < 1e-7 and net_error < 1e-7
    assert momentum < 1e-8 and level_error < 1e-8
    scale = DT * G * 1e-6
    return out, dict(continuity=water, global_budget=net_error, momentum=momentum, level_error=level_error,
                     loss_GJ=float(loss * scale), closure=closure, peak_m=peak)
