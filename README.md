<h1 align="center">Raspberry Pi 5 Automotive ECU Communication and Diagnostic System</h1>
<p align="center"><b>A miniature CAN-based ECU network with live monitoring and fault diagnostics.</b></p>
<p align="center">
<img src="https://img.shields.io/badge/Raspberry%20Pi-5-C51A4A?logo=raspberrypi&logoColor=white">
<img src="https://img.shields.io/badge/Arduino-UNO-00979D?logo=arduino&logoColor=white">
<img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white">
<img src="https://img.shields.io/badge/Protocol-CAN%20%2F%20SocketCAN-orange">
<img src="https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white">
<img src="https://img.shields.io/badge/License-MIT-green">
</p>

> **Project status:** software modules, firmware and unit tests are written. Hardware validation has **not** been recorded yet, and no measurements or screenshots are included. Items marked *Planned* are not implemented.

**Navigation:** [Introduction](#introduction) · [Architecture](#system-architecture) · [Hardware](#hardware-components) · [Install](#installation) · [Run](#execution) · [Faults](#diagnostic-fault-detection) · [Testing](#testing-and-validation) · [Docs](docs/) · [Limitations](#limitations)

## Introduction
An Arduino UNO acts as a simulated engine ECU and sends sensor data over CAN. A Raspberry Pi 5 receives, decodes and diagnoses it, logs it to CSV and shows it in a Streamlit dashboard.

## Problem statement
Learning automotive networking needs hands-on access to ECU communication and diagnostics, which real vehicles make costly and risky.

## Objectives
Transmit engine data over CAN, decode it on the Pi, detect abnormal conditions, monitor bus health, log records and display live values.

## Proposed solution
A low-cost two-node CAN bench: Arduino ECU, Raspberry Pi monitor, project-defined messages, rule-based diagnostics.

## System architecture
```mermaid
flowchart LR
  POT[Potentiometer] --> ARD[Arduino UNO<br/>Engine ECU]
  DHT[DHT11] --> ARD
  ARD -->|SPI| M1[MCP2515 #1]
  M1 <-->|CAN bus 500 kbps| M2[MCP2515 #2]
  M2 -->|SPI| PI[Raspberry Pi 5]
  PI --> LOG[(CSV log)]
  LOG --> DASH[Streamlit dashboard]
```

```mermaid
flowchart TD
  main[main.py] --> rx[can_receiver.py]
  rx --> dec[can_decoder.py]
  dec --> diag[diagnostic_engine.py]
  dec --> log[data_logger.py]
  diag --> log
  log --> csv[(ecu_log.csv)] --> app[dashboard/app.py]
```

## Hardware components
Raspberry Pi 5, Arduino UNO, 2x MCP2515 modules with transceivers, DHT11, potentiometer, breadboard and jumpers, 2x 120 Ω termination resistors, power supplies, level shifting where needed. See [hardware/component-list.md](hardware/component-list.md).

> ⚠️ Many MCP2515/TJA1050 modules are 5 V devices. Verify yours before connecting to 3.3 V Pi GPIO.

## Software requirements
Raspberry Pi OS, Python 3.10+, Arduino IDE (libraries: mcp2515 by autowp, Adafruit DHT), `can-utils`, packages in `requirements.txt`.

## Working principle
The Arduino reads throttle (potentiometer) and temperature (DHT11), derives a **simulated** RPM from throttle, and sends frame `0x100` every 100 ms and `0x200` every 1 s. The Pi decodes the big-endian payload, validates ranges, applies fault rules, logs, and the dashboard reads the log.

## CAN communication architecture
500 kbps, 11-bit IDs. Messages are **project-defined**, not standard OBD-II.

| ID | Bytes | Content |
|----|-------|---------|
| 0x100 | 0-1 | RPM (uint16) |
| | 2-3 | Temperature ×10 (int16, 0x7FFF = invalid) |
| | 4 | Throttle % |
| | 5 | Status (bit0 running, bit1 sensor fault, bit2 simulated temp) |
| | 6-7 | Counter |
| 0x200 | 0 / 1-2 / 3-4 | Sensor-fault flag / TX errors / sensor errors |

## Circuit connection overview
See [hardware/pin-configuration.md](hardware/pin-configuration.md) and [docs/circuit-connections.md](docs/circuit-connections.md).

## Installation
```bash
git clone https://github.com/<your-username>/raspberry-pi5-automotive-ecu-diagnostic-system.git
cd raspberry-pi5-automotive-ecu-diagnostic-system
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
Full steps: [docs/installation-guide.md](docs/installation-guide.md).

## Execution
Virtual CAN (no hardware):
```bash
./raspberry_pi/can_configuration/setup_can.sh vcan0
python raspberry_pi/main.py --channel vcan0      # terminal 1
python raspberry_pi/simulator.py vcan0           # terminal 2
streamlit run dashboard/app.py                   # terminal 3
```
Real hardware: `./raspberry_pi/can_configuration/setup_can.sh can0`, then `main.py --channel can0`.

## Expected output
The console prints RPM, temperature and throttle per frame and `ALERT: RAISED/CLEARED Fxxx` events. `ecu_log.csv` is created. The dashboard shows metrics, CAN status, active faults, history graphs and CSV download. Dashboard screenshot: *Planned*, to be added from a real run.

## Diagnostic fault detection
```mermaid
flowchart TD
  A[Frame or tick] --> B{Frame received?}
  B -- No --> C{No frame > 1 s?}
  C -- Yes --> F3[Raise F003]
  B -- Yes --> D{Valid payload?}
  D -- No --> F4[Raise F004]
  D -- Yes --> E{Temp >= limit?}
  E -- Yes --> F1[Raise F001]
  D -- Yes --> G{RPM >= limit?}
  G -- Yes --> F2[Raise F002]
```
| Code | Meaning | Clears when |
|------|---------|-------------|
| F001 | High temperature warning | Temp drops below limit minus hysteresis |
| F002 | Engine overspeed warning | RPM drops below limit minus hysteresis |
| F003 | CAN communication timeout | A valid frame arrives |
| F004 | Invalid sensor data | 5 consecutive good frames |

These are custom project codes, **not** official OBD-II DTCs. Details: [docs/diagnostic-codes.md](docs/diagnostic-codes.md).

## Testing and validation
Unit tests: `pytest`. Hardware test cases are listed in [docs/testing-and-validation.md](docs/testing-and-validation.md). **No hardware results are claimed yet.**

## Applications
Education, CAN/ECU prototyping, diagnostic logic experiments.

## Advantages
Low cost, modular Python, hardware-free testing with vcan0, readable logs.

## Limitations
RPM is simulated. DHT11 measures 0-50 °C ambient air, so the F001 limit is a demo value. No OBD-II/UDS, no security, and the dashboard reads a CSV file instead of a live bus.

## Future scope (Planned)
OBD-II/UDS services, more ECU nodes, SQLite storage, alerts, CAN FD.

## Contributors
Joshika Mary R
Jeeva S
Geoffrey Jones J
Rajalakshmi S


## References
Bosch CAN Specification 2.0 · Linux SocketCAN docs · python-can docs · MCP2515 datasheet · Raspberry Pi documentation.

## License
MIT, see [LICENSE](LICENSE).
