"""Testovi za metamodel/concepts.py."""

import datetime as dt

import pytest

from metamodel.concepts import *


def build_test_home() -> Home:
    """Kuća sa svim vrstama objekata, koju testovi ispod koriste."""
    living_room = Room(name="LivingRoom")
    temp = Sensor(name="temp", room=living_room, min_value=-20, max_value=50, unit="C")
    window = Sensor(name="window", room=living_room, values=["closed", "open"])
    heater = Actuator(name="heater", room=living_room, min_value=5, max_value=30, unit="C")
    lamp = Actuator(name="lamp", room=living_room, states=["off", "on"])

    heating = Rule(
        name="Heating",
        condition=AndCondition(parts=[
            Comparison(sensor=temp, operator=Operator.LT, value=18, for_seconds=600),
            NotCondition(operand=Comparison(sensor=window, operator=Operator.EQ, value="open")),
        ]),
        actions=[SetValue(actuator=heater, value=22), Notify(message="Heating on")],
        reads=[temp, window],
        controls=[heater],
    )
    blink = Rule(
        name="Blink",
        condition=TimeCondition(kind=TimeKind.BETWEEN, time=dt.time(22, 0), end_time=dt.time(6, 0)),
        actions=[Repeat(count=3, actions=[
            SetState(actuator=lamp, state="on"),
            Wait(seconds=1),
            SetState(actuator=lamp, state="off"),
        ])],
        controls=[lamp],
    )
    night = Mode(name="Night", includes=[blink], start_time=dt.time(22, 0), end_time=dt.time(6, 0))

    return Home(name="Apartment", rooms=[living_room], devices=[temp, window, heater, lamp],
                rules=[heating, blink], modes=[night])


def test_home_can_be_built():
    """Od klasa metamodela može da se sastavi cela kuća, uključujući ugnježdene uslove."""
    home = build_test_home()
    assert len(home.devices) == 4
    assert home.rules[0].condition.parts[1].operand.sensor.name == "window"


def test_references_point_to_same_objects():
    """Reference (reads, sensor, room) pokazuju na isti objekat, a ne na kopiju."""
    home = build_test_home()
    temp = home.find_device("temp")
    assert home.rules[0].reads[0] is temp
    assert home.rules[0].condition.parts[0].sensor is temp
    assert temp.room is home.rooms[0]


def test_find():
    """find_device, find_room i find_rule nalaze objekat po imenu, a za nepostojeće ime vraćaju None."""
    home = build_test_home()
    assert isinstance(home.find_device("lamp"), Actuator)
    assert home.find_device("missing") is None
    assert home.find_room("LivingRoom").name == "LivingRoom"
    assert home.find_rule("Heating") is home.rules[0]


def test_equal_content_means_equal_homes():
    """Dve kuće istog sadržaja su jednake (==), što koristi test loadera."""
    # load("models/home.drawio") mora biti == home iz models/home.py
    assert build_test_home() == build_test_home()


def test_enum_from_text():
    """Od znaka ili reči iz teksta dobija se literal nabrajanja, što koristi parser."""
    assert Operator(">") is Operator.GT
    assert TimeKind("between") is TimeKind.BETWEEN


def test_default_lists_are_not_shared():
    """Svaki objekat dobija svoju podrazumevanu listu (default_factory), a ne zajedničku."""
    living_room = Room(name="LivingRoom")
    a = Sensor(name="a", room=living_room)
    b = Sensor(name="b", room=living_room)
    a.values.append("x")
    assert b.values == []


@pytest.mark.parametrize("cls", [Device, Condition, Action])
def test_abstract_classes(cls):
    """Apstraktne klase ({abstract} na dijagramu) ne mogu da se naprave direktno."""
    with pytest.raises(TypeError):
        if cls is Device:
            cls(name="x", room=Room(name="r"))
        else:
            cls()


def test_keyword_only_arguments():
    """Objekti se prave samo sa imenovanim argumentima: Sensor(name="temp", ...), ne Sensor("temp", ...)."""
    with pytest.raises(TypeError):
        Sensor("temp", Room(name="r"))


def test_sensors_in_finds_nested_sensors():
    """sensors_in nalazi senzore i unutar and/not, i vraća iste objekte iz kuće."""
    home = build_test_home()
    heating = home.find_rule("Heating")       # temp < 18 for 10min and not window == open
    found = sensors_in(heating.condition)
    assert [s.name for s in found] == ["temp", "window"]
    assert found[0] is home.find_device("temp")


def test_sensors_in_time_condition_has_none():
    """Vremenski uslov ne koristi senzor, pa sensors_in vraća praznu listu."""
    blink = build_test_home().find_rule("Blink")
    assert sensors_in(blink.condition) == []


def test_actuators_in_looks_inside_repeat():
    """actuators_in nalazi aktuatore i unutar Repeat."""
    home = build_test_home()
    blink = home.find_rule("Blink")            # repeat 3 (lamp = on, wait 1s, lamp = off)
    found = actuators_in(blink.actions)
    assert [a.name for a in found] == ["lamp", "lamp"]
    assert found[0] is home.find_device("lamp")
