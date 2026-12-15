import csv

from can_decoder import EngineData
from data_logger import DataLogger


def test_log_rows(tmp_path):
    p = tmp_path / "log.csv"
    lg = DataLogger(p)
    lg.log(0x100, EngineData(1200, 30.5, 20, 1, 3))
    lg.log(event="RAISED F001 High temperature warning")
    lg.close()
    rows = list(csv.DictReader(p.open()))
    assert rows[0]["can_id"] == "0x100" and rows[0]["rpm"] == "1200"
    assert rows[1]["event"].startswith("RAISED F001")
