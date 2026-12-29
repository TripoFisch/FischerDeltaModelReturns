"""Coupled density difference and turbulence as a field diagnostic."""
import inspect
from pathlib import Path

import numpy as np
import head

G = 9.81
CD = G / 50**2
DRHO = .00075 / 1500.


def vertical(t, u, ec, h, law, length=30000.):
    # Positive EC contrast means saltier to seaward. Stable vertical contrast
    # is lower minus upper. The pressure force is the same as in head.py.
    y = np.full_like(u, np.nan)
    delta, jump, energy = 0., 0., 0.
    for i in range(len(u)):
        if not np.isfinite(u[i]+ec[i]):
            delta, jump, energy = 0., 0., 0.
            continue
        eq = np.sqrt(CD)*abs(u[i])
        if not i or not np.isfinite(y[i-1]):
            energy = eq**2
            y[i] = 0.
            continue
        dt = 60.*(t[i]-t[i-1])
        diff = DRHO*ec[i]
        pressure = .25*G*h*diff/length
        # Convert an along-estuary separation to the layer density jump.
        jump = np.clip(jump+dt*2*delta*diff/length, 0, abs(diff))
        if law == "critical":
            speed = np.sqrt(energy)
            speed += (eq-speed)*(-np.expm1(-dt*max(speed,eq)/h))
            energy = speed**2
            ri = G*.5*h*jump/max(4*delta**2, 1.e-12)
            reduction = 1./(1.+ri/.25)
            mix = 8*speed/(15*h)*reduction
        elif law == "budget":
            # Production per unit mass from tidal stirring. Implicit sink.
            energy = (energy+dt*eq**3/h)/(1+dt*np.sqrt(energy)/h)
            unbounded = 8*np.sqrt(energy)/(15*h)
            # Raising the center of mass by blending the two layers costs
            # g H times the reduction of fractional density contrast / 8.
            change = min(jump*(-np.expm1(-dt*unbounded)), 8*energy/(G*h))
            energy = max(0., energy-G*h*change/8)
            mix = 8*np.sqrt(energy)/(15*h)
            jump -= change
        else:
            raise ValueError(law)
        if law == "critical":
            jump *= np.exp(-dt*mix)
        assert -1e-15 <= jump <= abs(diff)+1e-15 and energy >= 0.
        a = 1./dt + mix
        d = pressure + delta/dt + a*u[i]
        delta = 2*d/(a+np.sqrt(a*a+4*CD/h*abs(d))) - u[i]
        y[i] = delta
    return y


def controls():
    t = np.arange(200)*6
    z = np.zeros(200)
    u = np.sin(2*np.pi*t/745.2)
    for law in ("critical","budget"):
        np.testing.assert_array_equal(vertical(t,z,z,6.,law),z)
        np.testing.assert_allclose(vertical(t,-u,z,6.,law),
                                   -vertical(t,u,z,6.,law), atol=1e-11)
        if law == "critical":
            np.testing.assert_allclose(vertical(t,u,z,6.,law),
                                       head.solve(t,u,z,6.,30000.), atol=1e-11)


def evaluate():
    controls()
    # Reuse the paired reader and the entire scoring routine from the
    # companion study, changing only the alternatives and common mask.
    ns = vars(head).copy()
    ns["vertical"] = vertical
    fast = inspect.getsource(head.prior).replace("def prior(", "def recent(")
    fast = fast.replace("ts-1500", "ts-240").replace("20 if site == \"MRZ\" else 80",
                                                   "4 if site == \"MRZ\" else 13")
    assert "ts-240" in fast and "else 13" in fast
    exec(compile(fast, "<four-hour data>", "exec"), ns)
    assess = inspect.getsource(head.assess)
    a = assess.index("    delta = {")
    b = assess.index("    assert all(np.isfinite", a)
    assess = assess[:a] + """
    mw, _ = recent("MRZ", month, t)
    ma, _ = recent("MAL", month, t)
    fast = mw-ma
    ok = np.isfinite(u+ec+fast)
    ec = np.where(ok, ec, np.nan)
    fast = np.where(ok, fast, np.nan)
    delta = {
        "mean": np.zeros_like(u),
        "km30": solve(t, u, ec, h, 30000),
        "critical": vertical(t, u, ec, h, "critical"),
        "budget": vertical(t, u, ec, h, "budget"),
        "recent": solve(t, u, fast, h, 30000),
        "both": vertical(t, u, fast, h, "budget"),
    }
""" + assess[b:]
    exec(compile(assess, "<alternative mixing>", "exec"), ns)
    main = inspect.getsource(head.main).replace("head-", "energy-")
    exec(compile(main, "<shared support>", "exec"), ns)
    ns["main"]()


if __name__ == "__main__":
    evaluate()
