"""SocketCAN reception with ID filtering."""
import can

import config


def open_bus(channel: str):
    filters = [{"can_id": i, "can_mask": 0x7FF, "extended": False}
               for i in (config.ENGINE_ID, config.DIAG_ID)]
    return can.Bus(interface="socketcan", channel=channel, can_filters=filters)


def receive(bus, timeout=0.1):
    """Return a data frame, or None if nothing usable arrived."""
    msg = bus.recv(timeout)
    if msg is None or msg.is_error_frame or msg.is_remote_frame:
        return None
    return msg
