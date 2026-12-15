"""Project settings. CAN IDs are project-defined, not OBD-II."""
ENGINE_ID = 0x100
DIAG_ID = 0x200
CHANNEL = "can0"             # use "vcan0" for virtual testing
HIGH_TEMP_C = 40.0           # demo value: DHT11 only measures 0-50 C
TEMP_HYSTERESIS_C = 2.0
OVERSPEED_RPM = 6000
RPM_HYSTERESIS = 200
MAX_VALID_RPM = 8000
TIMEOUT_S = 1.0
GOOD_FRAMES_TO_CLEAR = 5
LOG_FILE = "ecu_log.csv"
