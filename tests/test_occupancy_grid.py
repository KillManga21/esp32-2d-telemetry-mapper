from host.occupancy_grid import OccupancyGrid2D
from host.parser import TelemetryFrame


def test_obstacle_increases_endpoint_log_odds_and_frees_path():
    grid = OccupancyGrid2D(width_cells=60, height_cells=60, resolution_cm=10.0)
    frame = TelemetryFrame(timestamp_ms=100, angle_deg=0.0, distance_cm=100.0, heading_deg=0.0)
    grid.update_from_frame(frame)
    ox, oy = grid.world_to_grid(0.0, 0.0)
    mid_x, mid_y = grid.world_to_grid(50.0, 0.0)
    hit_x, hit_y = grid.world_to_grid(100.0, 0.0)
    assert grid.grid[mid_y, mid_x] < 0.0
    assert grid.grid[hit_y, hit_x] > 0.0
    assert grid.grid[oy, ox] <= 0.0


def test_out_of_bounds_reading_does_not_crash():
    grid = OccupancyGrid2D(width_cells=20, height_cells=20, resolution_cm=10.0)
    frame = TelemetryFrame(timestamp_ms=200, angle_deg=0.0, distance_cm=5000.0, heading_deg=0.0)
    grid.update_from_frame(frame)
    probs = grid.probabilities()
    assert probs.shape == (20, 20)
    assert (probs >= 0.0).all() and (probs <= 1.0).all()
