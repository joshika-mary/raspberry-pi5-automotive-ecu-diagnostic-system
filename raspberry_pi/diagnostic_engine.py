"""Fault detection for project codes F001-F004 (not official OBD-II DTCs)."""
import config

FAULTS = {
    "F001": "High temperature warning",
    "F002": "Engine overspeed warning",
    "F003": "CAN communication timeout",
    "F004": "Invalid sensor data",
}


class DiagnosticEngine:
    def __init__(self, now: float):
        self.active = {}   # code -> time raised
        self.cleared = []  # (code, raised, cleared)
        self.last_rx = now
        self._good = 0

    def _set(self, code, condition, now, events):
        if condition and code not in self.active:
            self.active[code] = now
            events.append(f"RAISED {code} {FAULTS[code]}")
        elif not condition and code in self.active:
            self.cleared.append((code, self.active.pop(code), now))
            events.append(f"CLEARED {code} {FAULTS[code]}")

    def _hysteresis(self, code, value, limit, margin):
        if code in self.active:
            return value > limit - margin
        return value >= limit

    def update(self, data, now: float) -> list[str]:
        """Call for every valid engine frame."""
        events = []
        self.last_rx = now
        self._set("F003", False, now, events)
        if data.temperature_c is None:
            self._good = 0
            self._set("F004", True, now, events)
        else:
            self._good += 1
            if self._good >= config.GOOD_FRAMES_TO_CLEAR:
                self._set("F004", False, now, events)
            self._set("F001", self._hysteresis(
                "F001", data.temperature_c, config.HIGH_TEMP_C,
                config.TEMP_HYSTERESIS_C), now, events)
        self._set("F002", self._hysteresis(
            "F002", data.rpm, config.OVERSPEED_RPM,
            config.RPM_HYSTERESIS), now, events)
        return events

    def invalid_frame(self, now: float) -> list[str]:
        events = []
        self._good = 0
        self._set("F004", True, now, events)
        return events

    def check_timeout(self, now: float) -> list[str]:
        events = []
        if now - self.last_rx > config.TIMEOUT_S:
            self._set("F003", True, now, events)
        return events
