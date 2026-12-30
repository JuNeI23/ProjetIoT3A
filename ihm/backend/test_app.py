from store import Store


def msg(temp=5, battery=90, uid="A1", present=True):
    return {"type": "state", "fridge": 1, "battery": battery, "temp": temp,
            "slots": [{"slot": 1, "present": present, "uid": uid},
                      {"slot": 2, "present": False, "uid": None},
                      {"slot": 3, "present": False, "uid": None}]}


def active(s):
    return {a["type"] for a in s.rows("SELECT type FROM alerts WHERE resolved_at IS NULL")}


def test_inventory_and_guidance():
    sent = []
    s = Store(":memory:", sent.append)
    s.state(msg(), now=100)
    assert s.overview()["fill"] == 33 and s.overview()["partial"]
    assert s.locate("A1", now=100) is None
    s.tick(now=131)
    assert [c["on"] for c in sent] == [True, False]
    s.locate("A1", now=132)
    s.state(msg(uid=None, present=False), now=133)
    assert sent[-1]["on"] is False
    assert s.locate("A1") == "Ce bac n'est pas stocké."


def test_fire_with_hysteresis_and_sensor_loss():
    s = Store(":memory:")
    s.state(msg(temp=60), now=100)  # 77 affiché
    assert "incendie" in active(s)
    assert "incendie" in s.locate("A1")
    s.state(msg(temp=50), now=101)  # 67 : reste en alerte
    assert "incendie" in active(s)
    s.state(msg(temp=None), now=102)
    assert {"incendie", "capteur température"} <= active(s)
    s.state(msg(temp=5), now=103)
    assert not active(s)


def test_offline_battery_anomaly():
    s = Store(":memory:")
    s.state(msg(battery=10, uid=None), now=100)
    assert {"batterie faible", "anomalie tiroir"} <= active(s)
    s.tick(now=200)
    assert "hors ligne" in active(s)
    assert s.overview()["fill"] is None
