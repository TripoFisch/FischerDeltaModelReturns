"""Use the target net flow as a constraint, then independently inspect the exchange component."""

from channels import channel_grid, save, solve, wind_from


def check(grid, drag):
    history = []

    def calc(head):
        r = solve(head, (0.0, 0.0), geometry=grid, observed=True, drag=drag)
        u, l = r["mean_last12h"]
        history.append([head, u, l])
        return u - l - 9500

    lo, hi = 0.0, 0.4
    if not calc(lo) < 0 < calc(hi):
        raise ValueError("head bracket does not span the net flow")
    for _ in range(8):
        mid = (lo + hi) / 2
        if calc(mid) > 0:
            hi = mid
        else:
            lo = mid
    head = (lo + hi) / 2
    result = {"root_steps": history}
    for k, wind in [
        ("calm", (0.0, 0.0)),
        ("sw", wind_from(14, 225)),
        ("ne", wind_from(14, 45)),
    ]:
        d = solve(head, wind, geometry=grid, observed=True, drag=drag)
        upper, lower = d["mean_last12h"]
        result[k] = dict(d, net_south=upper - lower)
        print(head, drag, k, round(upper), round(lower), flush=True)
    return result


if __name__ == "__main__":
    grid = channel_grid(True)
    save(
        "net_exchange",
        {str(drag): check(grid, drag) for drag in (0.0022, 0.001, 0.00022)},
    )
