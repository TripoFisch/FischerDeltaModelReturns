"""UTC target-window record extents, never a claim of finite or provider coverage (#267)."""

from collections.abc import Mapping
from dataclasses import dataclass


def _integer(value: int, name: str, minimum: int | None = None) -> None:
    if type(value) is not int or (minimum is not None and value < minimum):
        raise ValueError(f"{name} must be an integer" + (f" >= {minimum}" if minimum is not None else ""))


@dataclass(frozen=True)
class Window:
    """Future targets (origin, origin + duration], on the explicit UTC grid."""

    origin_utc_s: int
    duration_s: int
    target_step_s: int = 900

    def __post_init__(self):
        _integer(self.origin_utc_s, "origin")
        _integer(self.duration_s, "duration", 0)
        _integer(self.target_step_s, "target step", 1)
        if self.origin_utc_s % self.target_step_s or self.duration_s % self.target_step_s:
            raise ValueError("origin and duration must align exactly to the UTC target grid")

    def targets(self) -> range:
        return range(self.origin_utc_s + self.target_step_s,
                     self.origin_utc_s + self.duration_s + 1, self.target_step_s)

    def metadata(self) -> dict:
        return {"origin_utc_s": self.origin_utc_s, "duration_s": self.duration_s,
                "target_step_s": self.target_step_s, "target_convention": "(origin, origin+duration]",
                "first_target_utc_s": self.targets().start if self.duration_s else None,
                "last_target_utc_s": self.origin_utc_s + self.duration_s if self.duration_s else None,
                "target_count": len(self.targets())}


@dataclass(frozen=True)
class Axis:
    """A regular record axis, with an inclusive last record, not a value validity mask."""

    start_utc_s: int
    step_s: int
    count: int

    def __post_init__(self):
        _integer(self.start_utc_s, "axis start")
        _integer(self.step_s, "axis step", 1)
        _integer(self.count, "axis count", 0)

    def contains(self, target: int) -> bool:
        offset = target - self.start_utc_s
        return 0 <= offset < self.count * self.step_s and offset % self.step_s == 0

    def metadata(self) -> dict:
        return {"start_utc_s": self.start_utc_s, "step_s": self.step_s, "count": self.count,
                "last_record_utc_s": self.start_utc_s + (self.count - 1) * self.step_s if self.count else None}


def _summary(window: Window, present: list[bool]) -> dict:
    targets = window.targets()
    missing = []
    for t, ok in zip(targets, present, strict=True):
        if ok:
            continue
        if missing and missing[-1]["last_utc_s"] + window.target_step_s == t:
            missing[-1]["last_utc_s"] = t
            missing[-1]["count"] += 1
        else:
            missing.append({"first_utc_s": t, "last_utc_s": t, "count": 1})
    last = next((t for t, ok in zip(reversed(targets), reversed(present), strict=True) if ok), None)
    return {"status": "complete" if all(present) else "partial", "supported_targets": sum(present),
            "missing_targets": len(present) - sum(present), "missing_intervals": missing,
            "last_supported_target_utc_s": last,
            "missing_tail_s": window.origin_utc_s + window.duration_s - (window.origin_utc_s if last is None else last)}


def assess(window: Window, native: dict[str, Axis | None], published: dict[str, list[Axis]],
           *, strict: bool = False) -> dict:
    """Assess each required field independently; strict refuses incomplete *record extents* only.

    No clock is read, no input is mutated, and no source availability or finite-value
    support is inferred. A successful strict check is not a prospective-issuance gate.
    """
    if not native or set(native) != set(published):
        raise ValueError("native and published axes must name the same nonempty required fields")
    fields = {}
    for name, axis in native.items():
        n = [axis is not None and axis.contains(t) for t in window.targets()]
        matches = [sum(a.contains(t) for a in published[name]) for t in window.targets()]
        # Duplicate/overlapping records are ambiguous, not extra support.
        p = [count == 1 for count in matches]
        fields[name] = {"native_axis": axis.metadata() if axis else None,
                        "published_axes": [a.metadata() for a in published[name]],
                        "overlapping_published_targets": sum(count > 1 for count in matches),
                        "native": _summary(window, n), "published": _summary(window, p),
                        "native_and_published": _summary(window, [a and b for a, b in zip(n, p, strict=True)])}
    complete = all(f["native_and_published"]["status"] == "complete" for f in fields.values())
    result = {"schema": 1, "scope": "record-extent-only", "request": window.metadata(), "fields": fields,
              "record_extent_status": "complete" if complete else "partial",
              "finite_values": "not_assessed", "source_validity": "unknown", "input_available_by": None}
    if strict and not complete:
        raise ValueError("required forecast record extents do not cover every requested target")
    return result


PST_OFFSET_S = -28_800
DAY_S = 86_400

SUPPLIED_POLICIES = frozenset({"supplied", "supplied_measured", "supplied_forecast"})
KNOWN_POLICIES = SUPPLIED_POLICIES | frozenset({
    "interpolated", "extended", "held", "held_gap", "held_tail", "repeated", "climatology", "missing",
})


def pst_end_after(target_end_utc_s: int) -> int:
    """First fixed-PST (UTC-08:00) midnight strictly after `target_end_utc_s`.

    Using `pst_midnight(now) + ahead * 86400` truncates up to 24 hours when
    `now` falls later in the PST day, and an exact match omits the final target
    in right-open `[start, end)` FDF files (#267). Taking the first PST midnight
    strictly after `origin + duration` keeps DSM2's PST-midnight boundary while
    guaranteeing full `(origin, origin + duration]` coverage across UTC/Pacific
    date boundaries and daylight-saving transitions.
    """
    _integer(target_end_utc_s, "target end")
    local = target_end_utc_s + PST_OFFSET_S
    return (local // DAY_S + 1) * DAY_S - PST_OFFSET_S


def pst_coupled_end(clock_utc_s: int, duration_s: int) -> int:
    """Right-open fixed-PST bound for a quarter-hour network and hourly sea.

    Both meshes and their network must include the hourly sample on or
    immediately after the final public target. The public quarter-hour clock
    can be later than the floor of the hour used for the ocean metadata.
    Keep scoring and source timestamps on their original grids.
    """
    _integer(clock_utc_s, "clock")
    _integer(duration_s, "duration", 0)
    quarter, hour = 900, 3600
    target = clock_utc_s // quarter * quarter + duration_s
    bracket = (target + hour - 1) // hour * hour
    return pst_end_after(bracket)


def assess_forcing(window: Window, sources: Mapping[str, Mapping[int, str]]) -> dict:
    """Summarize per-source supplied vs held/repeated/extended forcing over `window` (#267).

    Distinguishes actual supplied forcing from declared extrapolation, hold,
    diurnal-repeat, or climatology fallback policies without mutating inputs.
    """
    if not sources:
        raise ValueError("sources must name at least one forcing stream")
    targets = list(window.targets())
    report_sources: dict[str, dict] = {}
    for name, table in sources.items():
        labels: list[str] = []
        for t in targets:
            pol = table.get(t, "missing")
            if pol not in KNOWN_POLICIES:
                raise ValueError(f"{name}: unknown forcing policy {pol!r}")
            labels.append(pol)
        segments: list[dict] = []
        counts: dict[str, int] = {}
        for t, pol in zip(targets, labels, strict=True):
            counts[pol] = counts.get(pol, 0) + 1
            if segments and segments[-1]["policy"] == pol and segments[-1]["last_utc_s"] + window.target_step_s == t:
                segments[-1]["last_utc_s"] = t
                segments[-1]["count"] += 1
            else:
                segments.append({"first_utc_s": t, "last_utc_s": t, "count": 1, "policy": pol})
        supplied_flags = [pol in SUPPLIED_POLICIES for pol in labels]
        supplied_n = sum(supplied_flags)
        missing_n = counts.get("missing", 0)
        last_sup = next((t for t, ok in zip(reversed(targets), reversed(supplied_flags), strict=True) if ok), None)
        first_non_sup_idx = next((i for i, ok in enumerate(supplied_flags) if not ok), len(targets))
        cont_horizon_s = first_non_sup_idx * window.target_step_s
        if not targets or supplied_n == len(targets):
            status = "fully_supplied"
        elif missing_n == 0:
            status = "extended_or_held"
        else:
            status = "partial"
        report_sources[name] = {
            "status": status,
            "supplied_targets": supplied_n,
            "non_supplied_targets": len(targets) - supplied_n,
            "missing_targets": missing_n,
            "last_supplied_target_utc_s": last_sup,
            "continuous_supplied_horizon_s": cont_horizon_s,
            "counts_by_policy": counts,
            "segments": segments,
        }
    statuses = {s["status"] for s in report_sources.values()}
    if statuses == {"fully_supplied"}:
        overall = "fully_supplied"
    elif "partial" in statuses:
        overall = "partial"
    else:
        overall = "extended_or_held"
    return {
        "schema": 1,
        "scope": "per-source-forcing-policy",
        "request": window.metadata(),
        "forcing_status": overall,
        "sources": report_sources,
    }
