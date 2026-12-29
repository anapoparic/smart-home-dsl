""" "home" napisana ručno kao objekti metamodela.

Ovo je isti model koji korisnik crta u models/home.drawio, samo zapisan u Pythonu.
Služi timu:
  - validator, generator i runtime mogu da rade odmah, bez loadera i parsera:
        from models.home import home
  - test loadera proverava da crtež daje isti rezultat:
        assert load("models/home.drawio")[0] == build_home()

Kuća je ona iz specifikacije (slike 1 i 2), uz jedno dodatno pravilo (WindowAlert)
i jedan režim bez vremena (Vacation), da bi model sadržao svaku klasu metamodela.

Redosled prostorija, uređaja, pravila i režima isti je kao na crtežu home.drawio.
"""

import datetime as dt

from metamodel.concepts import *


def build_home() -> Home:
    """Pravi novi objekat "home"."""

    # --- prostorije --------------------------------------------------------
    living_room = Room(name="LivingRoom")
    hallway = Room(name="Hallway")

    # --- uređaji -----------------------------------------------------------
    temp = Sensor(name="temp", room=living_room, min_value=-20, max_value=50, unit="C")
    window = Sensor(name="window", room=living_room, values=["closed", "open"])
    motion = Sensor(name="motion", room=hallway, values=["clear", "detected"])

    fan = Actuator(name="fan", room=living_room, states=["off", "on"])
    heater = Actuator(name="heater", room=living_room, min_value=5, max_value=30, unit="C")
    lamp = Actuator(name="lamp", room=hallway, states=["off", "on"])

    # --- pravila -----------------------------------------------------------

    # condition: temp > 25 and time after 18:00
    # actions:   fan = on
    cool_at_night = Rule(
        name="CoolAtNight",
        condition=AndCondition(parts=[
            Comparison(sensor=temp, operator=Operator.GT, value=25),
            TimeCondition(kind=TimeKind.AFTER, time=dt.time(18, 0)),
        ]),
        actions=[
            SetState(actuator=fan, state="on"),
        ],
        reads=[temp],
        controls=[fan],
    )

    # condition: temp < 18 for 10min and not window == open
    # actions:   heater = 22, notify "Heating on"
    heating = Rule(
        name="Heating",
        condition=AndCondition(parts=[
            Comparison(sensor=temp, operator=Operator.LT, value=18, for_seconds=600),
            NotCondition(operand=Comparison(sensor=window, operator=Operator.EQ, value="open")),
        ]),
        actions=[
            SetValue(actuator=heater, value=22),
            Notify(message="Heating on"),
        ],
        reads=[temp, window],
        controls=[heater],
    )

    # condition: motion == detected
    # actions:   lamp = on, wait 2min, lamp = off
    hall_light = Rule(
        name="HallLight",
        condition=Comparison(sensor=motion, operator=Operator.EQ, value="detected"),
        actions=[
            SetState(actuator=lamp, state="on"),
            Wait(seconds=120),
            SetState(actuator=lamp, state="off"),
        ],
        reads=[motion],
        controls=[lamp],
    )

    # dodatno pravilo (nije u specifikaciji): pokriva OrCondition, BETWEEN i Repeat
    # condition: (window == open or temp < 10) and time between 23:00 and 06:00
    # actions:   repeat 3 (lamp = on, wait 1s, lamp = off), notify "Check the window"
    window_alert = Rule(
        name="WindowAlert",
        condition=AndCondition(parts=[
            OrCondition(parts=[
                Comparison(sensor=window, operator=Operator.EQ, value="open"),
                Comparison(sensor=temp, operator=Operator.LT, value=10),
            ]),
            TimeCondition(kind=TimeKind.BETWEEN, time=dt.time(23, 0), end_time=dt.time(6, 0)),
        ]),
        actions=[
            Repeat(count=3, actions=[
                SetState(actuator=lamp, state="on"),
                Wait(seconds=1),
                SetState(actuator=lamp, state="off"),
            ]),
            Notify(message="Check the window"),
        ],
        reads=[window, temp],
        controls=[lamp],
    )

    # --- režimi ------------------------------------------------------------
    night = Mode(name="Night", includes=[hall_light], start_time=dt.time(22, 0), end_time=dt.time(6, 0))
    vacation = Mode(name="Vacation", includes=[heating])          # bez vremena: uključuje se ručno

    return Home(
        name="Home",
        rooms=[living_room, hallway],
        devices=[temp, window, fan, heater, motion, lamp],
        rules=[cool_at_night, heating, hall_light, window_alert],
        modes=[night, vacation],
    )


home = build_home()
