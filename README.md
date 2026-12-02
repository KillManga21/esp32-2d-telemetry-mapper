# ESP32 2D Telemetry Mapper

A lightweight 2D occupancy grid mapping engine built in Python for processing distance and heading telemetry streams from an ESP32/Arduino robot.

## Features
- **Telemetry Frame Parser (`host/parser.py`):** Validates incoming CSV frames (`timestamp_ms,angle_deg,distance_cm,heading_deg`) and rejects malformed or non-finite readings.
- **Log-Odds 2D Occupancy Grid (`host/occupancy_grid.py`):** Uses Bresenham raycasting to update free space along sensor beams and occupied cells at obstacle endpoints.
- **Unit Test Suite (`tests/`):** Automated `pytest` coverage for frame validation, raycasting updates, and boundary safety.

## Quick Start
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -v
```
