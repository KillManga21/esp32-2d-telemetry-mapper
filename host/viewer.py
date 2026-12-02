import argparse
import math
import random
import time
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from host.occupancy_grid import OccupancyGrid2D
from host.parser import parse_telemetry_line


def simulated_room_ray(angle_deg: float, half_size_cm: float = 220.0) -> float:
    rad = math.radians(angle_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    tx = abs(half_size_cm / cos_a) if abs(cos_a) > 1e-6 else float("inf")
    ty = abs(half_size_cm / sin_a) if abs(sin_a) > 1e-6 else float("inf")
    dist = min(tx, ty)
    # Add an interior pillar obstacle around 35-55 deg
    if 35.0 <= (angle_deg % 360.0) <= 55.0:
        dist = min(dist, 110.0)
    return max(5.0, dist + random.uniform(-2.5, 2.5))


def run_viewer(port: str | None = None, baud: int = 115200) -> None:
    grid = OccupancyGrid2D(width_cells=120, height_cells=120, resolution_cm=5.0)
    ser = None
    if port:
        import serial
        ser = serial.Serial(port, baud, timeout=0.05)

    fig, ax = plt.subplots(figsize=(6, 6))
    img = ax.imshow(grid.probabilities(), cmap="gray_r", vmin=0.0, vmax=1.0, origin="lower")
    ax.set_title("ESP32 2D Occupancy Grid Map")
    ax.set_xlabel("Grid X (cells)")
    ax.set_ylabel("Grid Y (cells)")
    plt.colorbar(img, ax=ax, label="Occupancy Probability")

    state = {"angle": 0.0, "t0": time.monotonic()}

    def update(_frame_idx: int):
        for _ in range(6):
            if ser is not None:
                raw = ser.readline().decode("utf-8", errors="ignore").strip()
                if not raw:
                    break
            else:
                ts = int((time.monotonic() - state["t0"]) * 1000)
                dist = simulated_room_ray(state["angle"])
                raw = f"{ts},{state["angle"]:.1f},{dist:.1f},0.0"
                state["angle"] = (state["angle"] + 3.0) % 360.0
            try:
                frame = parse_telemetry_line(raw)
                grid.update_from_frame(frame, max_range_cm=300.0)
            except ValueError:
                continue
        img.set_data(grid.probabilities())
        return [img]

    _anim = FuncAnimation(fig, update, interval=50, blit=True, cache_frame_data=False)
    try:
        plt.show()
    finally:
        if ser is not None:
            ser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Live 2D Occupancy Grid Viewer")
    parser.add_argument("--port", type=str, default=None, help="Serial port (e.g., COM3). Omit to run simulator.")
    parser.add_argument("--baud", type=int, default=115200, help="Serial baud rate")
    args = parser.parse_args()
    run_viewer(port=args.port, baud=args.baud)
