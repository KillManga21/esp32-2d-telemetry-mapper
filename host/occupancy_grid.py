import math
import numpy as np
from host.parser import TelemetryFrame


def bresenham_line(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    points: list[tuple[int, int]] = []
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        points.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy
    return points


class OccupancyGrid2D:
    def __init__(self, width_cells: int = 120, height_cells: int = 120, resolution_cm: float = 5.0, log_odds_occ: float = 0.85, log_odds_free: float = -0.40, log_odds_min: float = -4.0, log_odds_max: float = 4.0) -> None:
        if width_cells <= 0 or height_cells <= 0:
            raise ValueError('Grid dimensions must be positive')
        if resolution_cm <= 0.0:
            raise ValueError('resolution_cm must be positive')
        self.width_cells = width_cells
        self.height_cells = height_cells
        self.resolution_cm = resolution_cm
        self.log_odds_occ = log_odds_occ
        self.log_odds_free = log_odds_free
        self.log_odds_min = log_odds_min
        self.log_odds_max = log_odds_max
        self.origin_x = width_cells // 2
        self.origin_y = height_cells // 2
        self.grid = np.zeros((height_cells, width_cells), dtype=np.float32)

    def world_to_grid(self, x_cm: float, y_cm: float) -> tuple[int, int]:
        gx = int(round(self.origin_x + x_cm / self.resolution_cm))
        gy = int(round(self.origin_y + y_cm / self.resolution_cm))
        return gx, gy

    def in_bounds(self, gx: int, gy: int) -> bool:
        return 0 <= gx < self.width_cells and 0 <= gy < self.height_cells

    def update_from_frame(self, frame: TelemetryFrame, robot_x_cm: float = 0.0, robot_y_cm: float = 0.0, max_range_cm: float = 300.0) -> None:
        clamped_dist = min(frame.distance_cm, max_range_cm)
        hit_obstacle = frame.distance_cm <= max_range_cm
        world_angle_rad = math.radians(frame.heading_deg + frame.angle_deg)
        end_x_cm = robot_x_cm + clamped_dist * math.cos(world_angle_rad)
        end_y_cm = robot_y_cm + clamped_dist * math.sin(world_angle_rad)
        start_gx, start_gy = self.world_to_grid(robot_x_cm, robot_y_cm)
        end_gx, end_gy = self.world_to_grid(end_x_cm, end_y_cm)
        cells = bresenham_line(start_gx, start_gy, end_gx, end_gy)
        for gx, gy in cells[:-1]:
            if self.in_bounds(gx, gy):
                self.grid[gy, gx] = np.clip(self.grid[gy, gx] + self.log_odds_free, self.log_odds_min, self.log_odds_max)
        if cells:
            last_gx, last_gy = cells[-1]
            if self.in_bounds(last_gx, last_gy):
                delta = self.log_odds_occ if hit_obstacle else self.log_odds_free
                self.grid[last_gy, last_gx] = np.clip(self.grid[last_gy, last_gx] + delta, self.log_odds_min, self.log_odds_max)

    def probabilities(self) -> np.ndarray:
        return 1.0 - (1.0 / (1.0 + np.exp(self.grid)))
