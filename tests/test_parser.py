import pytest
from host.parser import TelemetryFrame, parse_telemetry_line


def test_parse_valid_four_field_frame():
    frame = parse_telemetry_line('1500, 45.0, 120.5, 90.0\n')
    assert frame == TelemetryFrame(timestamp_ms=1500, angle_deg=45.0, distance_cm=120.5, heading_deg=90.0)


def test_parse_valid_three_field_frame_defaults_heading():
    frame = parse_telemetry_line('200,0,50')
    assert frame.heading_deg == 0.0
    assert frame.distance_cm == 50.0


@pytest.mark.parametrize('bad_line', ['', '   ', '100,45', '100,45,20,0,extra', '-5,45,20,0', '100,45,0,0', '100,45,-10,0', '100,nan,20,0', 'not_an_int,45,20,0'])
def test_parse_invalid_lines_raise(bad_line: str):
    with pytest.raises(ValueError):
        parse_telemetry_line(bad_line)
