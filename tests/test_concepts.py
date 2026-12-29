"""Testovi za metamodel/concepts.py."""

import datetime as dt

import pytest

from metamodel.concepts import *


def napravi_kucu() -> Home:
    dnevna = Room(name="Dnevna")
    temp = Sensor(name="temp", room=dnevna, min_value=-20, max_value=50, unit="C")
    prozor = Sensor(name="prozor", room=dnevna, values=["closed", "open"])
    grejac = Actuator(name="grejac", room=dnevna, min_value=5, max_value=30, unit="C")
    lamp = Actuator(name="lamp", room=dnevna, states=["off", "on"])

    grejanje = Rule(
        name="Grejanje",
        condition=AndCondition(parts=[
            Comparison(sensor=temp, operator=Operator.LT, value=18, for_seconds=600),
            NotCondition(operand=Comparison(sensor=prozor, operator=Operator.EQ, value="open")),
        ]),
        actions=[SetValue(actuator=grejac, value=22), Notify(message="Grejem")],
        reads=[temp, prozor],
        controls=[grejac],
    )
    treptanje = Rule(
        name="Treptanje",
        condition=TimeCondition(kind=TimeKind.BETWEEN, time=dt.time(22, 0), end_time=dt.time(6, 0)),
        actions=[Repeat(count=3, actions=[
            SetState(actuator=lamp, state="on"),
            Wait(seconds=1),
            SetState(actuator=lamp, state="off"),
        ])],
        controls=[lamp],
    )
    noc = Mode(name="Noc", includes=[treptanje], start_time=dt.time(22, 0), end_time=dt.time(6, 0))

    return Home(name="Stan", rooms=[dnevna], devices=[temp, prozor, grejac, lamp],
                rules=[grejanje, treptanje], modes=[noc])


def test_kuca_se_moze_napraviti():
    home = napravi_kucu()
    assert len(home.devices) == 4
    assert home.rules[0].condition.parts[1].operand.sensor.name == "prozor"


def test_reference_pokazuju_na_iste_objekte():
    home = napravi_kucu()
    temp = home.find_device("temp")
    assert home.rules[0].reads[0] is temp
    assert home.rules[0].condition.parts[0].sensor is temp
    assert temp.room is home.rooms[0]


def test_find():
    home = napravi_kucu()
    assert isinstance(home.find_device("lamp"), Actuator)
    assert home.find_device("nepostojeci") is None
    assert home.find_room("Dnevna").name == "Dnevna"
    assert home.find_rule("Grejanje") is home.rules[0]


def test_dve_iste_kuce_su_jednake():
    # bitno za test loadera: load("stan.drawio") == stan.home
    assert napravi_kucu() == napravi_kucu()


def test_operator_iz_teksta():
    # parser od znaka iz teksta dobija literal nabrajanja
    assert Operator(">") is Operator.GT
    assert TimeKind("between") is TimeKind.BETWEEN


def test_podrazumevane_liste_nisu_deljene():
    dnevna = Room(name="Dnevna")
    a = Sensor(name="a", room=dnevna)
    b = Sensor(name="b", room=dnevna)
    a.values.append("x")
    assert b.values == []


@pytest.mark.parametrize("klasa", [Device, Condition, Action])
def test_apstraktne_klase(klasa):
    with pytest.raises(TypeError):
        if klasa is Device:
            klasa(name="x", room=Room(name="r"))
        else:
            klasa()


def test_samo_imenovani_argumenti():
    # kw_only: Sensor("temp", ...) nije dozvoljeno, mora Sensor(name="temp", ...)
    with pytest.raises(TypeError):
        Sensor("temp", Room(name="r"))
