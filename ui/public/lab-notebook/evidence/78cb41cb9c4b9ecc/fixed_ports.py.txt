"""Add both extra paths at the same time for a fixed equation count."""

from math import fsum
import copy
import liberty_ports

FIXED = ("closed", "eastfixed", "northfixed", "bothfixed")


def apply(net, h, mode):
    if mode not in FIXED:
        return liberty_ports.apply(net, h, mode)
    p = net.pool_names.index("liberty")
    if mode == "closed":
        # In coalescing parallel orifices the conductances add for both
        # signs of the head. Preserve the same raw list of opening columns.
        n0, h0 = copy.deepcopy((net, h))
        old = copy.deepcopy(n0.pools[p][1][0])
        columns = list(n0.pool_columns[p])
        x0 = list(h0.initial[2][p])
        liberty_ports.apply(n0, h0, "null")
        l, r = n0.pools[p][1]
        assert l[0] == r[0] == old[0] and l[3:] == r[3:] == old[3:]
        combine = (l[0], l[1] + r[1], l[2] + r[2], *l[3:])
        assert list(combine) == list(old) and columns == list(n0.pool_columns[p])[:-1]
        assert x0[0] == h0.initial[2][p][0] and x0[1] == fsum(h0.initial[2][p][1:])
    detail = liberty_ports.apply(net, h, "both")
    curve, ports, source = net.pools[p]
    east = 0.1 if mode in ("eastfixed", "bothfixed") else 0.0
    north = 0.05 if mode in ("northfixed", "bothfixed") else 0.0
    res = []
    for info, port, weight in zip(
        detail["ports"], ports, [1 - (east + north), east, north], strict=True
    ):
        a = (
            port[0],
            weight * detail["total_cin_m2"],
            weight * detail["total_cout_m2"],
            -1,
            [],
        )
        res.append(a)
        info.update(fraction=weight, cin_m2=a[1], cout_m2=a[2])
    net.pools[p] = (curve, res, source)
    assert (
        fsum(s[1] for s in res) == detail["total_cin_m2"]
        and fsum(s[2] for s in res) == detail["total_cout_m2"]
    )
    detail.update(mode=mode, merge_check=mode == "closed")
    return detail
