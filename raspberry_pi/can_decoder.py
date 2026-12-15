"""Decode and validate project CAN frames (big-endian). No hardware needed."""
import struct
from dataclasses import dataclass

import config

TEMP_INVALID = 0x7FFF


class DecodeError(ValueError):
    """Raised for malformed or out-of-range frames."""


@dataclass
class EngineData:
    rpm: int
    temperature_c: float | None  # None = sensor failure
    throttle_pct: int
    status: int
    counter: int

    @property
    def temperature_simulated(self) -> bool:
        return bool(self.status & 0x04)


def decode_engine(data: bytes) -> EngineData:
    if len(data) != 8:
        raise DecodeError(f"expected 8 bytes, got {len(data)}")
    rpm, raw_temp, throttle, status, counter = struct.unpack(">HhBBH", data)
    if rpm > config.MAX_VALID_RPM:
        raise DecodeError(f"RPM out of range: {rpm}")
    if throttle > 100:
        raise DecodeError(f"throttle out of range: {throttle}")
    temp = None if raw_temp == TEMP_INVALID else raw_temp / 10
    if temp is not None and not -40 <= temp <= 150:
        raise DecodeError(f"temperature out of range: {temp}")
    return EngineData(rpm, temp, throttle, status, counter)


def decode_diag(data: bytes) -> dict:
    if len(data) != 8:
        raise DecodeError(f"expected 8 bytes, got {len(data)}")
    flags, tx_errors, sensor_errors = struct.unpack(">BHH3x", data)
    return {"flags": flags, "tx_errors": tx_errors, "sensor_errors": sensor_errors}
