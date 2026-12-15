# Diagnostic Codes (custom, not official OBD-II)
Defaults are in `raspberry_pi/config.py`.
| Code | Detection | Response | Recovery |
|---|---|---|---|
| F001 | Temp ≥ 40 °C (demo value) | Alert and log | Temp < 38 °C |
| F002 | RPM ≥ 6000 | Alert and log | RPM < 5800 |
| F003 | No valid 0x100 frame for > 1 s | Alert and log | Next valid frame |
| F004 | Malformed frame, out-of-range value or sensor failure | Alert and log | 5 consecutive good frames |
