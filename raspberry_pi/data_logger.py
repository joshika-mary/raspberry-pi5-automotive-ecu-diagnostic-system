"""Append decoded data and diagnostic events to a CSV file."""
import csv
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ["timestamp", "can_id", "rpm", "temperature_c", "throttle_pct",
          "status", "counter", "event"]


class DataLogger:
    def __init__(self, path):
        path = Path(path)
        new = not path.exists() or path.stat().st_size == 0
        self._file = path.open("a", newline="", encoding="utf-8")
        self._writer = csv.DictWriter(self._file, fieldnames=FIELDS)
        if new:
            self._writer.writeheader()

    def log(self, can_id=None, data=None, event=""):
        row = {"timestamp": datetime.now(timezone.utc).isoformat(), "event": event}
        if can_id is not None:
            row["can_id"] = f"0x{can_id:03X}"
        if data is not None:
            row.update(vars(data))
        self._writer.writerow(row)
        self._file.flush()

    def close(self):
        self._file.close()
