"""Pomoćne provere za testove (koriste ih testovi za home.py i za loader)."""

from metamodel.concepts import *

def _is_in(obj, items) -> bool:
    """Da li je obj ISTI objekat kao neki element liste."""
    return any(obj is x for x in items)


def _sensors_in(condition: Condition):
    if isinstance(condition, Comparison):
        yield condition.sensor
    elif isinstance(condition, (AndCondition, OrCondition)):
        for part in condition.parts:
            yield from _sensors_in(part)
    elif isinstance(condition, NotCondition):
        yield from _sensors_in(condition.operand)


def _actuators_in(actions: list[Action]):
    for action in actions:
        if isinstance(action, (SetState, SetValue)):
            yield action.actuator
        elif isinstance(action, Repeat):
            yield from _actuators_in(action.actions)


def assert_references_inside(home: Home) -> None:
    """Proverava da svaka referenca pokazuje na objekat IZ OVE kuće.

    == poredi samo sadržaj, pa ne primećuje kopije: ako loader napravi senzor
    temp dva puta (jednom u devices, jednom u uslovu), == i dalje prolazi.
    Ova provera koristi `is` i hvata takve greške.
    """
    for device in home.devices:
        assert _is_in(device.room, home.rooms), \
            f"Uređaj {device.name}: prostorija {device.room.name} nije iz kuće"

    for rule in home.rules:
        for sensor in rule.reads:
            assert _is_in(sensor, home.devices), \
                f"Pravilo {rule.name}: reads {sensor.name} nije iz kuće"
        for actuator in rule.controls:
            assert _is_in(actuator, home.devices), \
                f"Pravilo {rule.name}: controls {actuator.name} nije iz kuće"
        for sensor in _sensors_in(rule.condition):
            assert _is_in(sensor, home.devices), \
                f"Pravilo {rule.name}: senzor {sensor.name} u uslovu nije iz kuće"
        for actuator in _actuators_in(rule.actions):
            assert _is_in(actuator, home.devices), \
                f"Pravilo {rule.name}: aktuator {actuator.name} u akcijama nije iz kuće"

    for mode in home.modes:
        for rule in mode.includes:
            assert _is_in(rule, home.rules), \
                f"Režim {mode.name}: pravilo {rule.name} nije iz kuće"
