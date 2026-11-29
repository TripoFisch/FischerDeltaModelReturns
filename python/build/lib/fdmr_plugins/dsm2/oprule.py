"""DWR's operating rules, in DSM2's own rule language, as our own (#120).

DSM2 HYDRO operates its gates and some flows by rules written in a small
language (DSM2 v8.5.1's `oprule` library and `oprule_interface`; ref:dsm2).
A rule is an action and a trigger:

    SET gate_op(gate=g, device=d, direction=to_node) TO ts(name=x) RAMP 60 MIN
    WHEN chan_stage(channel=185, dist=0) > 2.2

This module reads that language and runs it as DSM2 does, so that our own
solver can operate DWR's gates on its own water. What it follows, from the
library's source:

- **Triggering.** A rule starts when its trigger turns true: it was false
  (or never tested) and now is true. A trigger that stays true, such as
  TRUE, starts its rule once (`OperatingRule::testNewlyTriggered`).
- **Conflicts.** A rule that starts while another running rule acts on the
  same gate's device (or the same gate's installation, or the same flow) is
  put off, and tried again at the next test (`OperationManager::
  manageActivation`, `DSM2ModelInterfaceResolver`).
- **Actions.** A running action moves its variable from where it was toward
  its target by the ramp's fraction of time elapsed, abruptly without a
  ramp. When done, a variable DSM2 reads from a data source each step (a
  gate's operation, width, crest, height, count; a flow) keeps following the
  target expression from then on; one it does not (a gate's flow
  coefficient, its installation) keeps the last value set (`ModelAction`).
  WHILE runs actions together, THEN one after another.
- **Timing within a step** (`hydrolib/update_network.f90`): at a step's new
  time, every data-sourced variable takes its source's value, then running
  actions advance, then the step is solved; after it, triggers are tested on
  the new water, and a rule they start acts from the next step.

The language works in DSM2's units (feet, cubic feet per second); the model
interface handed in answers in them. Constructs no DWR rule uses (PREDICT,
ACCUMULATE, PID, LOOKUP, lagged values) are refused rather than guessed.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone

PST = 8 * 3600  # s: DSM2's clock is Pacific Standard Time all year
MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
REFUSED = {"predict", "accumulate", "pid", "ipid", "lookup"}
KEYWORDS = {"set", "to", "when", "while", "then", "ramp", "min", "and", "or", "not", "true", "false", "startup",
            "ifelse", "max2", "min2", "max3", "min3", "abs", "sqrt", "exp", "log", "ln", "datetime", "date",
            "season", "year", "month", "day", "hour", "dt"} | REFUSED
TOKEN = re.compile(r"""
    (?P<space>\s+)
  | (?P<date>[0-3][0-9](?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)(?:[12][0-9]{3})?)(?![A-Za-z0-9_@])
  | (?P<clock>[0-2][0-9]:[0-5][0-9])
  | (?P<number>(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][-+]?[0-9]+)?)
  | (?P<quoted>["'][^"']*["'])
  | (?P<name>[A-Za-z][_@A-Za-z0-9]*)
  | (?P<op><>|==|>=|<=|:=|[-+*/^()<>=,;\[\]])
""", re.VERBOSE | re.IGNORECASE)


class RuleError(ValueError):
    """A rule that cannot be read, or names something the model does not have."""


def tokens(text: str) -> list[tuple[str, str]]:
    out, i = [], 0
    while i < len(text):
        m = TOKEN.match(text, i)
        if not m:
            raise RuleError(f"cannot read {text[i:]!r} in {text!r}")
        i = m.end()
        kind = m.lastgroup
        if kind == "space":
            continue
        value = m.group(kind)
        if kind == "name" and value.lower() in KEYWORDS:
            kind, value = "kw", value.lower()
        elif kind == "name" and value.lower() in MONTHS:
            kind, value = "number", str(MONTHS[value.lower()])
        out.append((kind, value))
    return out


# --- Expressions -----------------------------------------------------------

@dataclass
class Node:
    """An expression: `ev(model)` gives its value; `timed` says whether its
    value can change in time (DSM2's isTimeDependent)."""

    ev: object
    timed: bool
    boolean: bool = False

    def __call__(self, model) -> float:
        return self.ev(model)


def const(v: float) -> Node:
    return Node(lambda m: v, False)


BINARY = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b, "/": lambda a, b: a / b,
          "^": lambda a, b: a ** b}
COMPARE = {"<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b,
           "==": lambda a, b: a == b, "<>": lambda a, b: a != b}
UNARY = {"abs": abs, "sqrt": math.sqrt, "exp": math.exp, "log": math.log10, "ln": math.log}


def pst_seconds(date: str, clock: str = "00:00") -> int:
    """A DSM2 date (01JAN2020) and time (12:00), Pacific Standard Time, as UTC seconds."""
    d = datetime.strptime(date.upper() + clock, "%d%b%Y%H:%M").replace(tzinfo=timezone.utc)
    return int(d.timestamp()) + PST


def _clock(m) -> datetime:
    return datetime.fromtimestamp(m.time - PST, timezone.utc)


def _minute_of_year(d: datetime) -> int:
    return (d.timetuple().tm_yday - 1) * 1440 + d.hour * 60 + d.minute


class Parser:
    """Recursive descent over DSM2's grammar (oprule/lib/parser/op_rule.y),
    with its precedence: OR below AND below NOT; comparisons; + and -; * and
    /; ^; a leading minus applies to what follows at the level of + and -."""

    def __init__(self, text: str, rules: Rules) -> None:
        self.text, self.toks, self.i, self.rules = text, tokens(text), 0, rules

    def peek(self, k: int = 0) -> tuple[str, str]:
        j = self.i + k
        return self.toks[j] if j < len(self.toks) else ("end", "")

    def take(self, value: str | None = None, kind: str | None = None) -> str:
        t = self.peek()
        if (value is not None and t[1].lower() != value) or (kind is not None and t[0] != kind):
            raise RuleError(f"expected {value or kind} at {t[1]!r} in {self.text!r}")
        self.i += 1
        return t[1]

    def at(self, value: str) -> bool:
        return self.peek()[1].lower() == value

    def done(self) -> None:
        if self.peek()[0] != "end":
            raise RuleError(f"unexpected {self.peek()[1]!r} in {self.text!r}")

    def boolean(self) -> Node:
        n = self.any_expr()
        if not n.boolean:
            raise RuleError(f"a trigger must be true or false: {self.text!r}")
        return n

    def number(self) -> Node:
        n = self.any_expr()
        if n.boolean:
            raise RuleError(f"a value was expected, not a condition: {self.text!r}")
        return n

    def any_expr(self) -> Node:
        return self.or_expr()

    def or_expr(self) -> Node:
        a = self.and_expr()
        while self.at("or"):
            self.take()
            b = self.and_expr()
            a = Node(lambda m, a=a, b=b: a(m) or b(m), a.timed or b.timed, True)
        return a

    def and_expr(self) -> Node:
        a = self.not_expr()
        while self.at("and"):
            self.take()
            b = self.not_expr()
            a = Node(lambda m, a=a, b=b: a(m) and b(m), a.timed or b.timed, True)
        return a

    def not_expr(self) -> Node:
        if self.at("not"):
            self.take()
            a = self.not_expr()
            return Node(lambda m, a=a: not a(m), a.timed, True)
        return self.comparison()

    def comparison(self) -> Node:
        a = self.sum_expr()
        op = self.peek()[1]
        if op in COMPARE:
            self.take()
            b = self.sum_expr()
            f = COMPARE[op]
            return Node(lambda m, a=a, b=b: f(a(m), b(m)), a.timed or b.timed, True)
        return a

    def sum_expr(self) -> Node:
        if self.at("-"):
            self.take()
            a = self.product()
            a = Node(lambda m, a=a: -a(m), a.timed)
        else:
            a = self.product()
        while self.peek()[1] in ("+", "-") and not a.boolean:
            f = BINARY[self.take()]
            b = self.product()
            a = Node(lambda m, a=a, b=b: f(a(m), b(m)), a.timed or b.timed)
        return a

    def product(self) -> Node:
        a = self.power()
        while self.peek()[1] in ("*", "/") and not a.boolean:
            f = BINARY[self.take()]
            b = self.power()
            a = Node(lambda m, a=a, b=b: f(a(m), b(m)), a.timed or b.timed)
        return a

    def power(self) -> Node:
        a = self.term()
        while self.at("^") and not a.boolean:
            self.take()
            b = self.term()
            a = Node(lambda m, a=a, b=b: a(m) ** b(m), a.timed or b.timed)
        return a

    def args(self) -> dict[str, str]:
        """`name=value, ...` inside brackets."""
        self.take("(")
        out = {}
        while not self.at(")"):
            key = self.take(kind="name").lower()
            self.take("=")
            kind, value = self.peek()
            if kind == "op" and value == "-":
                self.take()
                value = "-" + self.take(kind="number")
            else:
                self.take()
                value = value.strip("\"'")
            out[key] = value
            if self.at(",") or self.at(";"):
                self.take()
        self.take(")")
        return out

    def term(self) -> Node:
        kind, value = self.peek()
        low = value.lower()
        if kind == "number":
            self.take()
            return const(float(value))
        if value == "(":
            self.take()
            n = self.any_expr()
            self.take(")")
            return n
        if value == "-":  # a minus after an operator: 3 * -1
            self.take()
            a = self.power()
            return Node(lambda m, a=a: -a(m), a.timed)
        if kind == "kw":
            return self.keyword(low)
        if kind == "date":
            self.take()
            if len(value) == 5:  # a day of the year (15AUG), in minutes from its start
                mon, day = MONTHS[value[2:].lower()], int(value[:2])
                hm = self.take() if self.peek()[0] == "clock" else "00:00"
                h, mi = int(hm[:2]), int(hm[3:])
                return Node(lambda m: _minute_of_year(_clock(m).replace(month=mon, day=day, hour=h, minute=mi)), True)
            clock = self.take() if self.peek()[0] == "clock" else "00:00"
            return const(float(pst_seconds(value, clock)))
        if kind == "name":
            self.take()
            if self.peek(0)[1] == "(" and self.peek(1)[1].lower() == "t" and self.peek(2)[1] == "-":
                raise RuleError(f"lagged values are not interpreted (no DWR rule uses them): {self.text!r}")
            if low in self.rules.named:
                return self.rules.named[low]
            args = self.args() if self.at("(") else {}
            return self.rules.model_value(low, args, self.text)
        raise RuleError(f"unexpected {value!r} in {self.text!r}")

    def keyword(self, low: str) -> Node:
        self.take()
        if low in REFUSED:
            raise RuleError(f"{low.upper()} is not interpreted (no DWR rule uses it): {self.text!r}")
        if low in ("true", "startup"):
            return Node(lambda m: True, False, True)
        if low == "false":
            return Node(lambda m: False, False, True)
        if low in UNARY:
            self.take("(")
            a = self.number()
            self.take(")")
            f = UNARY[low]
            return Node(lambda m, a=a: f(a(m)), a.timed)
        if low in ("min2", "max2", "min3", "max3"):
            self.take("(")
            xs = [self.number()]
            while self.at(","):
                self.take()
                xs.append(self.number())
            self.take(")")
            if len(xs) != int(low[3]):
                raise RuleError(f"{low} takes {low[3]} values: {self.text!r}")
            f = min if low.startswith("min") else max
            return Node(lambda m, xs=xs: f(x(m) for x in xs), any(x.timed for x in xs))
        if low == "ifelse":
            self.take("(")
            c = self.boolean()
            self.take(",")
            a = self.number()
            self.take(",")
            b = self.number()
            self.take(")")
            return Node(lambda m: a(m) if c(m) else b(m), c.timed or a.timed or b.timed)
        if low in ("datetime", "date"):
            return Node(lambda m: float(m.time), True)
        if low == "season":
            return Node(lambda m: _minute_of_year(_clock(m)), True)
        if low == "dt":
            return Node(lambda m: float(m.dt), True)
        parts = {"year": lambda d: d.year, "month": lambda d: d.month, "day": lambda d: d.day,
                 "hour": lambda d: d.hour, "min": lambda d: d.minute}
        if low in parts:
            f = parts[low]
            return Node(lambda m: f(_clock(m)), True)
        raise RuleError(f"unexpected {low!r} in {self.text!r}")


# --- Variables and actions ---------------------------------------------------

@dataclass
class Variable:
    """One model setting a rule can act on. A `sourced` one takes its source's
    value at every step's start: a constant, or an expression (DSM2's data
    sources); one that is not keeps what was last set."""

    name: str
    value: float
    sourced: bool
    source: Node | None = None

    def refresh(self, model) -> None:
        if self.sourced and self.source is not None:
            self.value = float(self.source(model))


@dataclass
class Target:
    """What a SET acts on: one or two variables (a gate's operation in both
    directions) and what it conflicts with: ("gate", g) for a gate's
    installation, ("gate", g, d) for one of its devices, ("flow", name)."""

    variables: list[Variable]
    key: tuple
    sourced: bool

    def get(self) -> float:
        # Both directions read as the from-node one, as DSM2's get_device_op_coef does.
        return self.variables[-1].value

    def set(self, v: float) -> None:
        for x in self.variables:
            x.value = v

    def attach(self, node: Node, model) -> None:
        for x in self.variables:
            x.source = node if node.timed else const(float(node(model)))


def overlap(a: tuple, b: tuple) -> bool:
    """DSM2's conflict rule: the same flow; a gate's installation against
    anything on that gate; two actions on the same device of a gate."""
    if a[0] != b[0]:
        return False
    if a[0] == "flow":
        return a == b
    if len(a) == 2 or len(b) == 2:
        return a[1] == b[1]
    return a == b


class Action:
    parent: Action | None = None
    active: bool = False

    def leaves(self) -> list[SetAction]:
        raise NotImplementedError

    def complete(self, model) -> None:
        if self.parent is not None:
            self.parent.child_complete(model)


@dataclass(eq=False)
class SetAction(Action):
    """SET target TO expression [RAMP n MIN]."""

    target: Target
    expr: Node
    ramp: float = 0.0  # s
    elapsed: float = 0.0
    start: float = 0.0
    active: bool = False
    parent: Action | None = None

    def leaves(self) -> list[SetAction]:
        return [self]

    def set_active(self, on: bool, model) -> None:
        if on:
            self.elapsed = 0.0
            if not self.target.sourced:
                self.start = self.target.get()
        self.active = on

    def advance(self, dt: float, model) -> None:
        base = self.start if not self.target.sourced else self.target.get()
        self.elapsed += dt
        frac = self.elapsed / self.ramp if self.elapsed < self.ramp else 1.0
        self.target.set(base * (1.0 - frac) + float(self.expr(model)) * frac)
        if frac == 1.0:
            self.active = False
            if self.target.sourced:
                self.target.attach(self.expr, model)
            self.complete(model)


@dataclass(eq=False)
class Together(Action):
    """a WHILE b: both at once; done when both are."""

    parts: list[Action]
    active: bool = False
    parent: Action | None = None

    def leaves(self) -> list[SetAction]:
        return [x for p in self.parts for x in p.leaves()]

    def set_active(self, on: bool, model) -> None:
        for p in self.parts:
            if p.active != on:
                p.set_active(on, model)
        self.active = on

    def advance(self, dt: float, model) -> None:
        # Every part, done or not, as DSM2's ActionSet::advance does.
        for p in self.parts:
            p.advance(dt, model)

    def child_complete(self, model) -> None:
        if not any(p.active for p in self.parts):
            self.set_active(False, model)
            self.complete(model)


@dataclass(eq=False)
class InTurn(Action):
    """a THEN b: one after the other."""

    parts: list[Action]
    at: int = 0
    active: bool = False
    parent: Action | None = None

    def leaves(self) -> list[SetAction]:
        return [x for p in self.parts for x in p.leaves()]

    def set_active(self, on: bool, model) -> None:
        if on:
            self.at = 0
        self.parts[self.at].set_active(on, model)
        self.active = on

    def advance(self, dt: float, model) -> None:
        self.parts[self.at].advance(dt, model)

    def child_complete(self, model) -> None:
        self.at += 1
        if self.at == len(self.parts):
            self.active = False
            self.complete(model)
        else:
            self.parts[self.at].set_active(True, model)
            self.parts[self.at].advance(0.0, model)


@dataclass(eq=False)
class Rule:
    name: str
    action: Action
    trigger: Node
    was: bool = False  # the trigger's last value

    @property
    def active(self) -> bool:
        return self.action.active

    def newly_triggered(self, model) -> bool:
        now = bool(self.trigger(model))
        fired = now and not self.was
        self.was = now
        return fired


# --- The rule set --------------------------------------------------------------

@dataclass
class Rules:
    """DWR's rules over a model. `model` answers state and time queries in
    DSM2's units: `time` (UTC s), `dt` (s), `ts(name)`, `chan_stage(channel,
    dist)`, `chan_flow`, `chan_vel`, `res_stage(res)`, `res_flow(res, node)`,
    and `has(kind, ...)` to check that what a rule names exists. `variables`
    are the settings rules may act on, by key: ("gate_install", gate),
    ("gate_op", gate, device, "to_node"|"from_node"), ("gate_coef", ...),
    ("gate_width"|"gate_elev"|"gate_height"|"gate_nduplicate", gate,
    device), ("ext_flow", name). Names are matched without regard to case."""

    variables: dict[tuple, Variable]
    model: object = None
    named: dict[str, Node] = field(default_factory=dict)
    rules: list[Rule] = field(default_factory=list)

    def model_value(self, name: str, args: dict[str, str], text: str) -> Node:
        """A value read from the model or a setting, as an expression."""
        m = self.model
        if name == "ts":
            ts = args.get("name", "").lower()
            if not m.has("ts", ts):
                raise RuleError(f"time series unknown: {ts} in {text!r}")
            return Node(lambda mm: mm.ts(ts), True)
        if name in ("chan_stage", "chan_flow", "chan_vel"):
            ch = int(args["channel"])
            dist = args["dist"]
            if not m.has("channel", ch):
                raise RuleError(f"no channel {ch} in {text!r}")
            d = m.length(ch) if dist.lower() == "length" else float(dist)
            if d < 0 or d > m.length(ch):
                raise RuleError(f"channel {ch}: distance {d} beyond its length in {text!r}")
            f = getattr(m.__class__, name)
            return Node(lambda mm: f(mm, ch, d), True)
        if name == "res_stage":
            res = args["res"].lower()
            return Node(lambda mm: mm.res_stage(res), True)
        if name == "res_flow":
            res, node = args["res"].lower(), int(args["node"])
            return Node(lambda mm: mm.res_flow(res, node), True)
        if name in ("install", "open"):
            return const(1.0)
        if name in ("remove", "close"):
            return const(0.0)
        t = self.target(name, args, text)
        return Node(lambda mm: t.get(), t.sourced)

    def target(self, name: str, args: dict[str, str], text: str) -> Target:
        """A setting a SET may act on."""
        v = self.variables
        if name == "ext_flow":
            key = ("ext_flow", args.get("name", "").lower())
            if key not in v:
                raise RuleError(f"unknown external flow in {text!r}")
            return Target([v[key]], ("flow", key[1]), True)
        if name == "transfer_flow":
            raise RuleError(f"transfers are not in this network: {text!r}")
        gate = args.get("gate", "").lower()
        if ("gate_install", gate) not in v:
            raise RuleError(f"gate name not found: {gate} in {text!r}")
        if name == "gate_install":
            return Target([v[("gate_install", gate)]], ("gate", gate), False)
        device = args.get("device", "").lower()
        if name in ("gate_op", "gate_coef"):
            d = args.get("direction", "").lower()
            dirs = {"to_node": ["to_node"], "from_node": ["from_node"]}
            if name == "gate_op":
                dirs.update({"to_from_node": ["to_node", "from_node"], "bidir": ["to_node", "from_node"]})
            if d not in dirs:
                raise RuleError(f"illegal direction {d!r} in {text!r}")
            keys = [(name, gate, device, x) for x in dirs[d]]
        else:
            keys = [(name, gate, device)]
        if any(k not in v for k in keys):
            raise RuleError(f"gate {gate} has no device {device!r} (or no {name}) in {text!r}")
        return Target([v[k] for k in keys], ("gate", gate, device), name != "gate_coef")

    def define(self, name: str, text: str) -> None:
        """An OPRULE_EXPRESSION: a named value or condition for later rules."""
        p = Parser(text, self)
        n = p.any_expr()
        p.done()
        self.named[name.lower()] = n

    def action(self, p: Parser) -> Action:
        a = self.action_turn(p)
        parts = [a]
        while p.at("while"):
            p.take()
            parts.append(self.action_turn(p))
        if len(parts) == 1:
            return a
        out = Together(parts)
        for x in parts:
            x.parent = out
        return out

    def action_turn(self, p: Parser) -> Action:
        a = self.action_one(p)
        parts = [a]
        while p.at("then"):
            p.take()
            parts.append(self.action_one(p))
        if len(parts) == 1:
            return a
        out = InTurn(parts)
        for x in parts:
            x.parent = out
        return out

    def action_one(self, p: Parser) -> Action:
        if p.at("("):
            p.take()
            a = self.action(p)
            p.take(")")
            return a
        p.take("set")
        name = p.take(kind="name").lower()
        args = p.args()
        t = self.target(name, args, p.text)
        p.take("to")
        expr = p.number()
        ramp = 0.0
        if p.at("ramp"):
            p.take()
            ramp = float(p.take(kind="number")) * 60.0
            p.take("min")
        return SetAction(t, expr, ramp)

    def add(self, name: str, action: str, trigger: str) -> None:
        """An OPERATING_RULE row: its name, action and trigger, as written."""
        p = Parser(action, self)
        a = self.action(p)
        p.done()
        q = Parser(trigger, self)
        t = q.boolean()
        q.done()
        self.rules.append(Rule(name.lower(), a, t))

    # The step, as HYDRO takes it (hydrolib/update_network.f90).

    def before_step(self) -> None:
        """At a step's new time, before it is solved: every sourced setting
        takes its source's value, then running rules act."""
        m = self.model
        for x in self.variables.values():
            x.refresh(m)
        for r in self.rules:
            if r.active:
                r.action.advance(m.dt, m)

    def after_step(self) -> None:
        """After a step is solved: test the triggers on the new water and
        start the rules they fire, putting off any that conflicts with a
        running one (OperationManager::manageActivation)."""
        m = self.model
        for r in self.rules:
            if r.active or not r.newly_triggered(m):
                continue
            leaves = [x.target.key for x in r.action.leaves()]
            start = True
            for o in self.rules:
                if o is r or not o.active:
                    continue
                if any(overlap(a.target.key, b) for a in o.action.leaves() for b in leaves):
                    start = False
                    r.was = False  # deferActivation: it fires again at the next test
            if start:
                r.action.set_active(True, m)

    def running(self) -> list[str]:
        return [r.name for r in self.rules if r.active]
