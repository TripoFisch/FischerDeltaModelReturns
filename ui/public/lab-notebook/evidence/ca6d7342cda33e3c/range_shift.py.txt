"""Predeclared tide-aware follow-up. Same matched blocks and observational cutoff."""

import salt


def range_shift(model, held):
    # If a tidal excursion could explain the reading, leave the whole block alone.
    correction = (held - min(max(model), max(min(model), held))) / 2
    if correction:
        changed.append(len(model))
    shifted = [x + correction for x in model]
    assert min(shifted) >= 0
    assert abs((max(shifted) - min(shifted)) - (max(model) - min(model))) < 1e-8
    return shifted


if __name__ == "__main__":
    changed = []
    salt.main(range_shift, "range.csv")
    print(len(changed), "changed blocks,", sum(changed), "changed forecasts")
