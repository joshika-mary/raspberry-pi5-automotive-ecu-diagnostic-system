# Pin Configuration
**Raspberry Pi 5 to MCP2515 #2** (verify your module is 3.3 V compatible or level-shifted)
| MCP2515 | Pi |
|---|---|
| VCC | 3.3 V or 5 V per your module's rating |
| GND | GND |
| SI (MOSI) | GPIO10 |
| SO (MISO) | GPIO9 |
| SCK | GPIO11 |
| CS | GPIO8 (CE0) |
| INT | GPIO25 |

**Arduino UNO to MCP2515 #1**
| MCP2515 | UNO |
|---|---|
| VCC / GND | 5 V / GND |
| SI / SO / SCK | D11 / D12 / D13 |
| CS | D10 |
| INT | not used |

**Sensors:** DHT11 data D2, potentiometer wiper A0, ends to 5 V and GND.
**Bus:** CANH to CANH, CANL to CANL, common ground, 120 Ω at both ends.
