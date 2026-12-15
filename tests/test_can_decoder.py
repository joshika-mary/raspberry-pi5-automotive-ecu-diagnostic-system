import struct

import pytest

from can_decoder import DecodeError, decode_engine


def frame(rpm=1000, temp=250, thr=50, st=1, cnt=7):
    return struct.pack(">HhBBH", rpm, temp, thr, st, cnt)


def test_valid_frame():
    d = decode_engine(frame())
    assert (d.rpm, d.temperature_c, d.throttle_pct, d.counter) == (1000, 25.0, 50, 7)


def test_invalid_temperature_sentinel():
    assert decode_engine(frame(temp=0x7FFF)).temperature_c is None


@pytest.mark.parametrize("data", [b"\x00" * 7, frame(thr=101), frame(rpm=9000)])
def test_rejects_bad_frames(data):
    with pytest.raises(DecodeError):
        decode_engine(data)
