"""Svaka klasa odgovara jednoj klasi sa dijagrama metamodel/metamodel.drawio."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from enum import Enum


# ---------------------------------------------------------------------------
# Nabrajanja i tipovi podataka
# ---------------------------------------------------------------------------

class Operator(Enum):
    GT = ">"
    LT = "<"
    GE = ">="
    LE = "<="
    EQ = "=="
    NE = "!="


class TimeKind(Enum):
    AFTER = "after"
    BEFORE = "before"
    BETWEEN = "between"


# «dataType» Value: broj (25, -3.5) ili reč (detected)
Value = float | str


def _forbid_direct_instance(obj: object, abstract_cls: type) -> None:
    """Sprečava pravljenje objekta apstraktne klase (npr. Device(...))."""
    if type(obj) is abstract_cls:
        raise TypeError(f"{abstract_cls.__name__} je apstraktna klasa")


# ---------------------------------------------------------------------------
# Kuća, prostorije i uređaji
# ---------------------------------------------------------------------------

@dataclass(kw_only=True)
class Room:
    name: str


@dataclass(kw_only=True)
class Device:
    """{abstract}"""
    name: str
    room: Room                                   # referenca, tačno 1

    def __post_init__(self) -> None:
        _forbid_direct_instance(self, Device)


@dataclass(kw_only=True)
class Sensor(Device):
    min_value: float | None = None
    max_value: float | None = None
    unit: str | None = None
    values: list[str] = field(default_factory=list)


@dataclass(kw_only=True)
class Actuator(Device):
    min_value: float | None = None
    max_value: float | None = None
    unit: str | None = None
    states: list[str] = field(default_factory=list)       # {ordered}


# ---------------------------------------------------------------------------
# Uslovi
# ---------------------------------------------------------------------------

@dataclass(kw_only=True)
class Condition:
    """{abstract}"""

    def __post_init__(self) -> None:
        _forbid_direct_instance(self, Condition)


@dataclass(kw_only=True)
class Comparison(Condition):
    sensor: Sensor
    operator: Operator
    value: Value
    for_seconds: int | None = None


@dataclass(kw_only=True)
class TimeCondition(Condition):
    kind: TimeKind
    time: dt.time
    end_time: dt.time | None = None              # samo za BETWEEN


@dataclass(kw_only=True)
class AndCondition(Condition):
    parts: list[Condition]                       # kompozicija, 2..*


@dataclass(kw_only=True)
class OrCondition(Condition):
    parts: list[Condition]                       # kompozicija, 2..*


@dataclass(kw_only=True)
class NotCondition(Condition):
    operand: Condition                           # kompozicija, tačno 1


# ---------------------------------------------------------------------------
# Akcije
# ---------------------------------------------------------------------------

@dataclass(kw_only=True)
class Action:
    """{abstract}"""

    def __post_init__(self) -> None:
        _forbid_direct_instance(self, Action)


@dataclass(kw_only=True)
class SetState(Action):
    actuator: Actuator
    state: str


@dataclass(kw_only=True)
class SetValue(Action):
    actuator: Actuator
    value: float


@dataclass(kw_only=True)
class Wait(Action):
    seconds: int


@dataclass(kw_only=True)
class Notify(Action):
    message: str


@dataclass(kw_only=True)
class Repeat(Action):
    count: int
    actions: list[Action]                        # kompozicija, 1..*, {ordered}


# ---------------------------------------------------------------------------
# Pravila, režimi i kuća
# ---------------------------------------------------------------------------

@dataclass(kw_only=True)
class Rule:
    name: str
    condition: Condition                         # kompozicija, tačno 1
    actions: list[Action]                        # kompozicija, 1..*, {ordered}
    reads: list[Sensor] = field(default_factory=list)        # referenca, 0..*
    controls: list[Actuator] = field(default_factory=list)   # referenca, 0..*


@dataclass(kw_only=True)
class Mode:
    name: str
    includes: list[Rule] = field(default_factory=list)       # referenca, 0..*
    start_time: dt.time | None = None
    end_time: dt.time | None = None


@dataclass(kw_only=True)
class Home:
    name: str
    rooms: list[Room] = field(default_factory=list)          # kompozicija, 1..*
    devices: list[Device] = field(default_factory=list)      # kompozicija, 0..*
    rules: list[Rule] = field(default_factory=list)          # kompozicija, 0..*
    modes: list[Mode] = field(default_factory=list)          # kompozicija, 0..*

    def find_device(self, name: str) -> Device | None:
        """Vraća prvi uređaj sa datim imenom, ili None ako ga nema."""
        return next((d for d in self.devices if d.name == name), None)

    def find_room(self, name: str) -> Room | None:
        """Vraća prvu prostoriju sa datim imenom, ili None ako je nema."""
        return next((r for r in self.rooms if r.name == name), None)

    def find_rule(self, name: str) -> Rule | None:
        """Vraća prvo pravilo sa datim imenom, ili None ako ga nema."""
        return next((r for r in self.rules if r.name == name), None)

def sensors_in(condition: Condition) -> list[Sensor]:
    """Svi senzori koje uslov koristi, uključujući ugnježdene."""
    if isinstance(condition, Comparison):
        return [condition.sensor]
    if isinstance(condition, (AndCondition, OrCondition)):
        return [s for part in condition.parts for s in sensors_in(part)]
    if isinstance(condition, NotCondition):
        return sensors_in(condition.operand)
    return []                                   # TimeCondition


def actuators_in(actions: list[Action]) -> list[Actuator]:
    """Svi aktuatori koje akcije koriste, uključujući one unutar Repeat."""
    result = []
    for action in actions:
        if isinstance(action, (SetState, SetValue)):
            result.append(action.actuator)
        elif isinstance(action, Repeat):
            result.extend(actuators_in(action.actions))
    return result
