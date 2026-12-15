from can_decoder import EngineData
from diagnostic_engine import DiagnosticEngine


def d(rpm=1000, temp=25.0):
    return EngineData(rpm, temp, 10, 1, 0)


def test_overspeed_raise_and_clear():
    e = DiagnosticEngine(0)
    assert "RAISED F002 Engine overspeed warning" in e.update(d(rpm=6100), 1)
    e.update(d(rpm=1000), 2)
    assert "F002" not in e.active and e.cleared[0][0] == "F002"


def test_high_temperature():
    e = DiagnosticEngine(0)
    e.update(d(temp=41), 1)
    assert "F001" in e.active


def test_timeout_and_recovery():
    e = DiagnosticEngine(0)
    e.check_timeout(5)
    assert "F003" in e.active
    e.update(d(), 6)
    assert "F003" not in e.active


def test_sensor_failure_sets_f004():
    e = DiagnosticEngine(0)
    e.update(d(temp=None), 1)
    assert "F004" in e.active
