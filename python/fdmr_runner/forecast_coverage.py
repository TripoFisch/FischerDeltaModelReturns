"""UTC target-window record extents, never a claim of finite or provider coverage (#267)."""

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
