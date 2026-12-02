from dataclasses import dataclass
import math


@dataclass(frozen=True)
class TelemetryFrame:
    timestamp_ms: int
    angle_deg: float
    distance_cm: float
    heading_deg: float = 0.0


def parse_telemetry_line(line: str) -> TelemetryFrame:
    if not line or not line.strip():
        raise ValueError('Empty telemetry line')
    parts = [p.strip() for p in line.strip().split(',')]
    if len(parts) not in (3, 4):
        raise ValueError(f'Expected 3 or 4 comma-separated fields, got {len(parts)}')
    timestamp_ms = int(parts[0])
    angle_deg = float(parts[1])
    distance_cm = float(parts[2])
    heading_deg = float(parts[3]) if len(parts) == 4 else 0.0
    for val, name in ((angle_deg, 'angle_deg'), (distance_cm, 'distance_cm'), (heading_deg, 'heading_deg')):
        if not math.isfinite(val):
            raise ValueError(f'{name} must be finite')
    if timestamp_ms < 0:
        raise ValueError('timestamp_ms cannot be negative')
    if distance_cm <= 0.0:
        raise ValueError('distance_cm must be greater than 0')
    return TelemetryFrame(timestamp_ms=timestamp_ms, angle_deg=angle_deg, distance_cm=distance_cm, heading_deg=heading_deg)
