"""Testovi za metamodel/concepts.py."""

import datetime as dt

import pytest

from metamodel.concepts import *


def build_test_home() -> Home:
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
    home = build_test_home()
    assert len(home.devices) == 4
    assert home.rules[0].condition.parts[1].operand.sensor.name == "window"


def test_references_point_to_same_objects():
    home = build_test_home()
    temp = home.find_device("temp")
    assert home.rules[0].reads[0] is temp
    assert home.rules[0].condition.parts[0].sensor is temp
    assert temp.room is home.rooms[0]


def test_find():
    home = build_test_home()
    assert isinstance(home.find_device("lamp"), Actuator)
    assert home.find_device("missing") is None
    assert home.find_room("LivingRoom").name == "LivingRoom"
    assert home.find_rule("Heating") is home.rules[0]


def test_equal_content_means_equal_homes():
    # bitno za test loadera: load("apartment.drawio") == apartment.home
    assert build_test_home() == build_test_home()


def test_enum_from_text():
    # parser od znaka iz teksta dobija literal nabrajanja
    assert Operator(">") is Operator.GT
    assert TimeKind("between") is TimeKind.BETWEEN


def test_default_lists_are_not_shared():
    living_room = Room(name="LivingRoom")
    a = Sensor(name="a", room=living_room)
    b = Sensor(name="b", room=living_room)
    a.values.append("x")
    assert b.values == []


@pytest.mark.parametrize("cls", [Device, Condition, Action])
def test_abstract_classes(cls):
    with pytest.raises(TypeError):
        if cls is Device:
            cls(name="x", room=Room(name="r"))
        else:
            cls()


def test_keyword_only_arguments():
    # kw_only: Sensor("temp", ...) nije dozvoljeno, mora Sensor(name="temp", ...)
    with pytest.raises(TypeError):
        Sensor("temp", Room(name="r"))
