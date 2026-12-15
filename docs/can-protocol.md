# CAN Protocol Notes
- **What/why:** CAN is a multi-master serial bus with robust error handling, used in vehicles to link ECUs with few wires.
- **Architecture:** differential pair CANH/CANL, nodes broadcast frames, receivers filter by ID.
- **Frame:** SOF, 11-bit ID, RTR, control/DLC, 0-8 data bytes, CRC, ACK, EOF.
- **Arbitration:** a lower ID wins non-destructively because dominant bits override recessive ones.
- **Bitrate:** all nodes must match; this project uses 500 kbps.
- **Termination:** 120 Ω at each end; about 60 Ω measured with power off.
- **SPI to MCP2515:** the Pi talks SPI to the controller; the Linux `mcp251x` driver exposes it as `can0`.
- **SocketCAN:** CAN interfaces appear as network devices; `python-can` reads them. `vcan0` is a virtual loopback.
