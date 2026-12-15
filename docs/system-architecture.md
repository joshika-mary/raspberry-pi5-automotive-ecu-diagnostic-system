# System Architecture
```mermaid
flowchart LR
  S[Sensors] --> E[Arduino ECU] --> C[CAN bus] --> P[Raspberry Pi] --> D[Diagnostics, log, dashboard]
```
```mermaid
flowchart TD
  A[Receive frame] --> B{ID 0x100?}
  B -- No --> X[Decode 0x200 or ignore]
  B -- Yes --> C[Decode and validate]
  C -- Error --> F[Raise F004, log INVALID]
  C -- OK --> G[Update diagnostics] --> H[Log row and events]
```
```mermaid
flowchart LR
  F[Valid frame] --> R[CSV data row]
  E[Fault event] --> V[CSV event row]
  R --> K[(ecu_log.csv)]
  V --> K --> D[Dashboard and download]
```
