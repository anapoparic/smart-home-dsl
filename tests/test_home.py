"""Testovi za models/home.py."""

import datetime as dt

from metamodel.concepts import *
from models.home import home, build_home
from tests.utils import assert_references_inside


def all_objects(home: Home):
    """Svi objekti metamodela u kući (za proveru da je svaka klasa pokrivena)."""
    def walk_condition(c):
        yield c
        if isinstance(c, (AndCondition, OrCondition)):
            for p in c.parts:
                yield from walk_condition(p)
        elif isinstance(c, NotCondition):
            yield from walk_condition(c.operand)

    def walk_actions(actions):
        for a in actions:
            yield a
            if isinstance(a, Repeat):
                yield from walk_actions(a.actions)

    yield home
    yield from home.rooms
    yield from home.devices
    yield from home.modes
    for rule in home.rules:
        yield rule
        yield from walk_condition(rule.condition)
        yield from walk_actions(rule.actions)


def test_references_point_inside_home():
    """Svaka referenca pokazuje na isti objekat iz kuće, a ne na kopiju (== to ne vidi)."""
    assert_references_inside(home)


def test_every_metamodel_class_is_used():
    """Kuća sadrži bar jedan objekat svake klase, da bi generator i runtime imali primer svega."""
    used = {type(o) for o in all_objects(home)}
    expected = {
        Home, Room, Sensor, Actuator, Rule, Mode,
        Comparison, TimeCondition, AndCondition, OrCondition, NotCondition,
        SetState, SetValue, Wait, Notify, Repeat,
    }
    assert expected <= used, f"Nisu pokrivene: {expected - used}"


def test_build_home_creates_new_objects():
    """Svaki poziv build_home() daje novu kuću, pa izmena u jednom testu ne kvari druge."""
    a, b = build_home(), build_home()
    assert a == b                 # isti sadržaj
    assert a is not b             # ali različiti objekti
    a.devices[0].name = "changed"
    assert b.devices[0].name == "temp"


def test_names_are_unique_identifiers():
    """Imena su jedinstvena i ispravna Python imena, da bi primer prošao validator."""
    for group in (home.rooms, home.devices, home.rules, home.modes):
        names = [x.name for x in group]
        assert len(names) == len(set(names)), f"Duplikat u {names}"
        assert all(n.isidentifier() for n in names), f"Neispravno ime u {names}"


def test_heating_rule():
    """Stablo najsloženijeg uslova (and, not, for) odgovara tekstu u komentaru pravila."""
    # condition: temp < 18 for 10min and not window == open
    rule = home.find_rule("Heating")
    temp = home.find_device("temp")
    window = home.find_device("window")

    assert isinstance(rule.condition, AndCondition)
    first, second = rule.condition.parts
    assert first == Comparison(sensor=temp, operator=Operator.LT, value=18, for_seconds=600)
    assert isinstance(second, NotCondition)
    assert second.operand.sensor is window

    assert [type(a) for a in rule.actions] == [SetValue, Notify]
    assert rule.actions[0].value == 22


def test_hall_light_action_order():
    """Akcije su zapisane tačnim redosledom, jer je redosled akcija bitan."""
    # actions: lamp = on, wait 2min, lamp = off
    rule = home.find_rule("HallLight")
    lamp = home.find_device("lamp")
    assert rule.actions == [
        SetState(actuator=lamp, state="on"),
        Wait(seconds=120),
        SetState(actuator=lamp, state="off"),
    ]


def test_modes():
    """Režim sa vremenom važenja i režim bez njega (ručni) imaju prava pravila i vremena."""
    night, vacation = home.modes
    assert night.includes == [home.find_rule("HallLight")]
    assert (night.start_time, night.end_time) == (dt.time(22, 0), dt.time(6, 0))
    assert vacation.start_time is None and vacation.end_time is None
