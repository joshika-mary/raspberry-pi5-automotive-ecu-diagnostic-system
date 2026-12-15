"""SIMULATED ECU for testing without hardware. Sends on vcan0 by default."""
import math
import struct
import sys
import time

import can

import config

channel = sys.argv[1] if len(sys.argv) > 1 else "vcan0"
counter = 0
with can.Bus(interface="socketcan", channel=channel) as bus:
    try:
        while True:
            wave = (math.sin(counter / 50) + 1) / 2
            payload = struct.pack(">HhBBH", int(800 + 5700 * wave),
                                  int(300 + 150 * wave), int(100 * wave),
                                  0x05, counter & 0xFFFF)
            bus.send(can.Message(arbitration_id=config.ENGINE_ID,
                                 data=payload, is_extended_id=False))
            counter += 1
            time.sleep(0.1)
    except KeyboardInterrupt:
        pass
