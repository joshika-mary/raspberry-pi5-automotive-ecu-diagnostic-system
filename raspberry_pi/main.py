"""Entry point: receive -> decode -> diagnose -> log."""
import argparse
import time

import can

import config
from can_decoder import DecodeError, decode_diag, decode_engine
from can_receiver import open_bus, receive
from data_logger import DataLogger
from diagnostic_engine import DiagnosticEngine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", default=config.CHANNEL)
    parser.add_argument("--log", default=config.LOG_FILE)
    args = parser.parse_args()

    try:
        bus = open_bus(args.channel)
    except (OSError, can.CanError) as exc:
        raise SystemExit(f"Cannot open {args.channel}: {exc}")
    logger = DataLogger(args.log)
    diag = DiagnosticEngine(time.monotonic())
    print(f"Listening on {args.channel}. Ctrl+C to stop.")
    try:
        while True:
            msg = receive(bus)
            now = time.monotonic()
            events = []
            if msg is not None:
                try:
                    if msg.arbitration_id == config.ENGINE_ID:
                        data = decode_engine(bytes(msg.data))
                        events = diag.update(data, now)
                        logger.log(msg.arbitration_id, data)
                        print(f"RPM={data.rpm} TEMP={data.temperature_c} "
                              f"THR={data.throttle_pct}%")
                    else:
                        print("ECU diag:", decode_diag(bytes(msg.data)))
                except DecodeError as exc:
                    events = diag.invalid_frame(now)
                    logger.log(msg.arbitration_id, event=f"INVALID {exc}")
            events += diag.check_timeout(now)
            for event in events:
                print("ALERT:", event)
                logger.log(event=event)
    except KeyboardInterrupt:
        pass
    except can.CanError as exc:
        print(f"CAN error: {exc}")
    finally:
        logger.close()
        bus.shutdown()


if __name__ == "__main__":
    main()
