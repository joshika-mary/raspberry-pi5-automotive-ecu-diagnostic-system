# Testing and Validation
**Status:** unit tests are written (`pytest`). Hardware tests below are **not yet executed**; record results in the last column.
| ID | Test | Procedure | Expected | Result |
|---|---|---|---|---|
| T1 | CAN communication | `candump can0` | Frames on 0x100 every ~100 ms | Pending |
| T2 | Decoding | Compare known frame with output | Values match | Pending |
| T3 | Sensor reading | Warm DHT11, turn pot | Temp and throttle track | Pending |
| T4 | RPM variation | Sweep pot | RPM 800 to 6500 | Pending |
| T5 | Temp threshold | Heat sensor past limit (or lower `HIGH_TEMP_C`) | F001 raised, then cleared | Pending |
| T6 | Timeout | Disconnect CANH | F003 after ~1 s, clears on reconnect | Pending |
| T7 | Invalid message | `cansend can0 100#00` | F004 raised | Pending |
| T8 | Logging | Run 1 minute | CSV rows and events present | Pending |
| T9 | Dashboard | Run beside `main.py` | Values, status and faults update | Pending |
